"""
Mandate STUB v0 -- "boredom" proxy analysis (Z12 / Z2), per handoff_2026-08-12.md
step 2. Replays the 30 detailed games logged under run_tag='baseline' in
sim_log.sqlite (same seed -> deterministic replay, verified below against the
stored action log) to reconstruct per-round VB, which the current schema does
not persist. Computes five proxy metrics -- NOT definitions of "fun", see
zasady_hry_v0.md and STATUS.md's Z12 row:

  1. Action-distribution entropy per policy per round (repetition over time)
  2. Lag-1 "autocorrelation" (repeat rate) of each policy's action sequence
  3. zlib compression ratio of each game's action log (repetitiveness proxy)
  4. Suspense profile (Ely et al.): belief-in-eventual-winner trajectory,
     quadratic variation as a suspense score; stacker-family vs. explorer-
     family wins compared
  5. Trajectory clustering: bigram-vector cosine similarity + greedy
     clustering of the 30 games' whole-game action sequences

Stdlib only (matches the rest of this repo -- no numpy/scipy available).
Read-only: does not touch sim_log.sqlite.
"""
import argparse
import math
import random
import sqlite3
import zlib
from collections import Counter

from engine import new_game, run_round, Config, MAX_ROUNDS
from policies_rational import POLICIES, generic_policy

POLICY_NAMES = list(POLICIES.keys())
ACTION_TYPES = ["explore", "send", "recruit", "strengthen_home", "strengthen_planet", "withdraw"]


# ---------------------------------------------------------------- replay ----

def replay_game(seed, marker_defense_power, actions_divisor, planet_power_cap=None):
    """Reproduces exactly what run_sim_logged.py did to produce this game_id:
    same rng-consumption order (policy-permutation shuffle happens on the same
    rng object before the game itself runs), so the resulting board and action
    sequence are bit-identical to what got logged."""
    rng = random.Random(seed)
    perm = POLICY_NAMES[:]
    rng.shuffle(perm)
    seat_policy = {j: perm[j] for j in range(4)}
    policies_by_idx = {j: POLICIES[perm[j]] for j in range(4)}
    config = Config(marker_defense_power=marker_defense_power, actions_divisor=actions_divisor,
                     planet_power_cap=planet_power_cap)

    game = new_game(rng, config=config)
    game.action_log = []
    game.capture_log = []
    vb_by_round = []  # list of {seat: vb} snapshots, one per completed round
    while not game.ended and game.round_no < MAX_ROUNDS:
        run_round(game, policies_by_idx, generic_policy=generic_policy)
        vb_by_round.append({p.idx: p.vb for p in game.players})
    if not game.ended:
        game.end_reason = "max_rounds_cap"
        best = max(game.players, key=lambda p: p.vb)
        game.winner = best.idx
    return game, seat_policy, vb_by_round


def verify_replay_matches_log(conn, game_id, game, seat_policy):
    """Sanity check: replayed action_log must match the stored actions table
    exactly (same length, same sequence of (round, seat, action, target))."""
    stored = [tuple(r) for r in conn.execute(
        "SELECT round, seat, action, target_planet FROM actions "
        "WHERE game_id=? ORDER BY rowid", (game_id,)
    ).fetchall()]  # sqlite3.Row != plain tuple even with equal contents -- must coerce first
    replayed = [(e["round"], e["player"], e["action"], e["target"]) for e in game.action_log]
    return stored == replayed


# --------------------------------------------------------------- metrics ----

def shannon_entropy(counter):
    total = sum(counter.values())
    if total == 0:
        return None
    ent = 0.0
    for c in counter.values():
        if c == 0:
            continue
        p = c / total
        ent -= p * math.log2(p)
    return ent


def cosine(vec_a, vec_b):
    keys = set(vec_a) | set(vec_b)
    dot = sum(vec_a.get(k, 0) * vec_b.get(k, 0) for k in keys)
    na = math.sqrt(sum(v * v for v in vec_a.values()))
    nb = math.sqrt(sum(v * v for v in vec_b.values()))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def greedy_cluster(vectors, threshold):
    """vectors: list of (label, Counter). Greedy single-link clustering:
    each new item joins the first existing cluster with a member above
    `threshold` cosine similarity, else starts a new cluster."""
    clusters = []  # list of list[(label, vec)]
    for label, vec in vectors:
        placed = False
        for cluster in clusters:
            if any(cosine(vec, v) >= threshold for _, v in cluster):
                cluster.append((label, vec))
                placed = True
                break
        if not placed:
            clusters.append([(label, vec)])
    return clusters


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-tag", default="baseline")
    ap.add_argument("--db", default="sim_log.sqlite")
    ap.add_argument("--cluster-threshold", type=float, default=0.90)
    ap.add_argument("--git-commit", default=None,
                     help="ruleset version whose detailed games to analyze; default = the "
                          "newest version present in the run_tag. A run_tag can hold "
                          "detailed batches from several versions (often with identical "
                          "seeds, see run_sim_logged.py's fixed default --seed), so pooling "
                          "them would double-count duplicate games -- one version at a time.")
    args = ap.parse_args()

    conn = sqlite3.connect(args.db)
    conn.row_factory = sqlite3.Row
    versions = [r[0] for r in conn.execute(
        "SELECT git_commit FROM games WHERE run_tag=? AND detailed=1 "
        "GROUP BY git_commit ORDER BY MAX(game_id)", (args.run_tag,))]
    if args.git_commit is not None:
        target_commit = args.git_commit
        if target_commit not in versions:
            raise SystemExit(f"no detailed games for git_commit={target_commit!r} in "
                             f"run_tag={args.run_tag!r}; available: {versions}")
    else:
        target_commit = versions[-1] if versions else None  # newest = highest game_id
    rows = conn.execute(
        "SELECT game_id, seed, marker_defense_power, actions_divisor, planet_power_cap, "
        "winner_seat, winner_policy, rounds_played, end_reason FROM games "
        "WHERE run_tag=? AND detailed=1 AND git_commit IS ? ORDER BY game_id",
        (args.run_tag, target_commit)
    ).fetchall()
    print(f"=== Boredom-proxy analysis: run_tag={args.run_tag!r}, "
          f"git_commit={target_commit!r}, {len(rows)} detailed games ===")
    if len(versions) > 1:
        print(f"(run_tag also holds detailed games from other versions: "
              f"{[v for v in versions if v != target_commit]} -- pass --git-commit to compare)")
    print()

    games = []
    mismatches = 0
    for row in rows:
        game, seat_policy, vb_by_round = replay_game(
            row["seed"], row["marker_defense_power"], row["actions_divisor"],
            row["planet_power_cap"])
        ok = verify_replay_matches_log(conn, row["game_id"], game, seat_policy)
        if not ok:
            mismatches += 1
        assert game.winner == row["winner_seat"], (
            f"game_id={row['game_id']}: replay winner {game.winner} != logged {row['winner_seat']}")
        assert game.rounds_played == row["rounds_played"]
        games.append({
            "game_id": row["game_id"], "game": game, "seat_policy": seat_policy,
            "vb_by_round": vb_by_round, "winner_policy": row["winner_policy"],
        })
    conn.close()

    print(f"Replay fidelity: {len(rows) - mismatches}/{len(rows)} games' replayed action_log "
          f"byte-for-byte match the stored `actions` table (winner_seat + rounds_played matched "
          f"on all {len(rows)}).")
    if mismatches:
        print("  WARNING: action_log mismatches found -- results below are still self-consistent "
              "(computed from the replay, not the stored log) but replay != what was logged.")
    print()

    # -- 1) action-distribution entropy per policy per round -----------------
    print("--- 1) Action-distribution entropy per policy per round ---")
    print("(bits, over the 6 action types; pooled across all 30 games at each round index; "
          "n = number of Commander-turns pooled into that round's distribution)\n")
    by_policy_round = {name: {} for name in POLICY_NAMES}  # name -> round -> Counter
    for g in games:
        for e in g["game"].action_log:
            policy = g["seat_policy"][e["player"]]
            r = e["round"]
            by_policy_round[policy].setdefault(r, Counter())[e["action"]] += 1

    max_round = max(r for pr in by_policy_round.values() for r in pr) if games else -1
    header = f"{'round':>5} | " + " | ".join(f"{name:>13}" for name in POLICY_NAMES)
    print(header)
    print("-" * len(header))
    entropy_series = {name: [] for name in POLICY_NAMES}
    for r in range(max_round + 1):
        cells = []
        for name in POLICY_NAMES:
            counter = by_policy_round[name].get(r)
            if not counter or sum(counter.values()) < 3:
                cells.append(f"{'--':>13}")
                continue
            ent = shannon_entropy(counter)
            entropy_series[name].append((r, ent))
            cells.append(f"{ent:>10.2f} n{sum(counter.values()):<2}")
        print(f"{r:>5} | " + " | ".join(cells))

    print("\nTrend (mean entropy, first half of that policy's rounds vs. second half; "
          "n>=3 rounds only):")
    for name in POLICY_NAMES:
        series = entropy_series[name]
        if len(series) < 4:
            print(f"  {name:14s} not enough rounds with n>=3 to split")
            continue
        mid = len(series) // 2
        first = sum(e for _, e in series[:mid]) / mid
        second = sum(e for _, e in series[mid:]) / (len(series) - mid)
        print(f"  {name:14s} first-half={first:.2f}  second-half={second:.2f}  "
              f"delta={second - first:+.2f}  max_possible={math.log2(len(ACTION_TYPES)):.2f}")

    # -- 2) lag-1 repeat rate per policy --------------------------------------
    print("\n--- 2) Lag-1 action \"autocorrelation\" (repeat rate) per policy ---")
    print("(P(action_t == action_t-1) within one player's own action sequence, pooled "
          "across all instances of that policy across all 30 games; baseline = 1/n_types "
          "if actions were i.i.d. uniform, but the actual per-policy action-type mix isn't "
          "uniform, so also report each policy's own type-frequency-implied baseline)\n")
    per_player_seq = {}  # (game_id, seat) -> list of actions in play order
    for g in games:
        for e in g["game"].action_log:
            per_player_seq.setdefault((g["game_id"], e["player"]), []).append(e["action"])

    policy_repeat = {name: [0, 0] for name in POLICY_NAMES}  # [repeats, total_pairs]
    policy_type_counts = {name: Counter() for name in POLICY_NAMES}
    for g in games:
        for seat, policy in g["seat_policy"].items():
            seq = per_player_seq.get((g["game_id"], seat), [])
            policy_type_counts[policy].update(seq)
            for a, b in zip(seq, seq[1:]):
                policy_repeat[policy][1] += 1
                if a == b:
                    policy_repeat[policy][0] += 1

    for name in POLICY_NAMES:
        reps, total = policy_repeat[name]
        rate = reps / total if total else None
        counts = policy_type_counts[name]
        n = sum(counts.values())
        implied_baseline = sum((c / n) ** 2 for c in counts.values()) if n else None
        print(f"  {name:14s} repeat_rate={rate:.3f}  (n={total} consecutive pairs)  "
              f"iid_baseline_for_its_own_mix={implied_baseline:.3f}  "
              f"excess={rate - implied_baseline:+.3f}")

    # -- 3) zlib compression ratio of per-game action log ---------------------
    print("\n--- 3) zlib compression ratio of each game's action log (lower = more repetitive) ---")
    ratios = []
    ratios_by_winner_family = {"stack": [], "explore": []}
    for g in games:
        text = "\n".join(f"{e['round']},{e['player']},{e['action']},{e['target']}"
                          for e in g["game"].action_log).encode()
        comp = zlib.compress(text, level=9)
        ratio = len(comp) / len(text) if text else None
        ratios.append(ratio)
        fam = "stack" if "stack" in g["winner_policy"] else "explore"
        ratios_by_winner_family[fam].append(ratio)
    mean_ratio = sum(ratios) / len(ratios)
    print(f"  mean={mean_ratio:.3f}  min={min(ratios):.3f}  max={max(ratios):.3f}  "
          f"(n={len(ratios)} games)")
    for fam, vals in ratios_by_winner_family.items():
        if vals:
            print(f"  winner-family={fam:8s} mean_ratio={sum(vals)/len(vals):.3f}  n={len(vals)}")

    # -- 4) suspense profile (Ely et al.) --------------------------------------
    print("\n--- 4) Suspense profile (Ely et al. quadratic-variation proxy) ---")
    print("belief_i(t) = max(VB_i(t),0) normalized across alive players to sum 1 each round "
          "(uniform over alive players if all <=0). Suspense score = sum_t (belief_winner(t) "
          "- belief_winner(t-1))^2, belief_winner(0):=1/4. Higher = more back-and-forth about "
          "who wins; a fast single jump to ~1 that then sits flat (snowball) scores LOW despite "
          "one big swing, because only the first jump contributes -- flag this proxy's limits "
          "below.\n")
    suspense_rows = []
    for g in games:
        winner = g["game"].winner
        belief_prev = 0.25
        commit_round = None
        suspense = 0.0
        for r, vb in enumerate(g["vb_by_round"]):
            alive_seats = list(vb.keys())  # all seats present in snapshot (eliminated players
                                            # still appear in game.players; treat non-negative
                                            # VB as the belief mass, eliminated ~ VB<0 -> 0)
            scores = {s: max(vb[s], 0) for s in alive_seats}
            total = sum(scores.values())
            if total == 0:
                belief = {s: 1 / len(alive_seats) for s in alive_seats}
            else:
                belief = {s: sc / total for s, sc in scores.items()}
            bw = belief.get(winner, 0.0)
            suspense += (bw - belief_prev) ** 2
            if commit_round is None and bw >= 0.5:
                commit_round = r
            belief_prev = bw
        suspense_rows.append({
            "game_id": g["game_id"], "winner_policy": g["winner_policy"],
            "suspense": suspense, "commit_round": commit_round,
            "rounds_played": g["game"].rounds_played,
        })

    for row in suspense_rows:
        cr = row["commit_round"] if row["commit_round"] is not None else "never>=0.5"
        print(f"  game {row['game_id']:3d}  winner={row['winner_policy']:14s} "
              f"rounds={row['rounds_played']:3d}  suspense={row['suspense']:.3f}  "
              f"commit_round={cr}")

    print("\nBy winner family:")
    for fam in ("stack", "explore"):
        vals = [r for r in suspense_rows if fam in r["winner_policy"]]
        if not vals:
            continue
        mean_susp = sum(r["suspense"] for r in vals) / len(vals)
        commits = [r["commit_round"] for r in vals if r["commit_round"] is not None]
        mean_commit = sum(commits) / len(commits) if commits else None
        commit_frac = (len(commits) / len(vals)) if vals else None
        mean_rounds = sum(r["rounds_played"] for r in vals) / len(vals)
        print(f"  {fam:8s} n={len(vals):2d}  mean_suspense={mean_susp:.3f}  "
              f"mean_commit_round={mean_commit if mean_commit is None else round(mean_commit,1)}  "
              f"(reached >=0.5 belief in {commit_frac*100:.0f}% of games)  "
              f"mean_rounds_played={mean_rounds:.1f}  "
              f"mean_commit_frac_of_game={'n/a' if mean_commit is None else round(mean_commit/mean_rounds,2)}")

    # -- 5) trajectory clustering ----------------------------------------------
    print("\n--- 5) Trajectory clustering (whole-game action bigrams, greedy cosine clustering) ---")
    print(f"(threshold={args.cluster_threshold}; label = game_id/winner_policy)\n")
    vectors = []
    for g in games:
        seq = [e["action"] for e in g["game"].action_log]
        bigrams = Counter(zip(seq, seq[1:]))
        label = f"{g['game_id']}/{g['winner_policy']}"
        vectors.append((label, bigrams))
    clusters = greedy_cluster(vectors, args.cluster_threshold)
    clusters.sort(key=len, reverse=True)
    print(f"{len(clusters)} clusters out of {len(vectors)} games "
          f"(order-dependent greedy clustering -- a coarse count, not a stable partition):")
    for i, cluster in enumerate(clusters):
        labels = ", ".join(label for label, _ in cluster)
        print(f"  cluster {i} (n={len(cluster)}): {labels}")


if __name__ == "__main__":
    main()
