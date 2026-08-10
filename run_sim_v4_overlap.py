import random
from collections import Counter, defaultdict
from policies_rational import POLICIES, generic_policy
from engine import run_game, Config

N_TRIALS = 3000
POLICY_NAMES = list(POLICIES.keys())  # explorer, lean_explore, lean_stack, stacker


def overlap(vals_a, vals_b):
    """Multiset overlap between two 2-value identity lists (0,1,2)."""
    ca, cb = Counter(vals_a), Counter(vals_b)
    return sum((ca & cb).values())


def main():
    master_rng = random.Random(11)
    cfg = Config()  # current settings: no levers

    win_by_policy = Counter()
    trials_by_policy = Counter()

    # stacker-specific: bucket by MAX overlap with any single rival
    stacker_win_by_maxoverlap = Counter()
    stacker_trials_by_maxoverlap = Counter()
    # also bucket by SUM overlap across all 3 rivals (total value crowding)
    stacker_win_by_sumoverlap = Counter()
    stacker_trials_by_sumoverlap = Counter()

    rounds_list = []

    for _ in range(N_TRIALS):
        rng = random.Random(master_rng.randrange(1 << 30))
        perm = POLICY_NAMES[:]
        rng.shuffle(perm)
        policies_by_idx = {i: POLICIES[perm[i]] for i in range(4)}

        game = run_game(rng, policies_by_idx, config=cfg, generic_policy=generic_policy)
        rounds_list.append(game.rounds_played)

        for i in range(4):
            trials_by_policy[perm[i]] += 1
        if game.winner is not None:
            win_by_policy[perm[game.winner]] += 1

        stacker_idx = perm.index("stacker")
        stacker_vals = [c.value for c in game.players[stacker_idx].commanders]
        overlaps = []
        for i in range(4):
            if i == stacker_idx:
                continue
            rival_vals = [c.value for c in game.players[i].commanders]
            overlaps.append(overlap(stacker_vals, rival_vals))
        max_ov = max(overlaps)
        sum_ov = sum(overlaps)

        stacker_trials_by_maxoverlap[max_ov] += 1
        stacker_trials_by_sumoverlap[sum_ov] += 1
        if game.winner == stacker_idx:
            stacker_win_by_maxoverlap[max_ov] += 1
            stacker_win_by_sumoverlap[sum_ov] += 1

    print(f"=== N={N_TRIALS}, current settings (15 planet, dup-identity scoring, no levers) ===\n")

    print("-- Overall win rate by policy --")
    for name in POLICY_NAMES:
        w, t = win_by_policy[name], trials_by_policy[name]
        print(f"  {name:14s} {w:5d}/{t:5d}  ({100*w/t:.1f}%)")

    print(f"\n-- mean rounds to end: {sum(rounds_list)/len(rounds_list):.1f} --")

    print("\n-- Stacker win rate BY MAX overlap with any single rival (0/1/2 shared values) --")
    for ov in sorted(stacker_trials_by_maxoverlap):
        w, t = stacker_win_by_maxoverlap[ov], stacker_trials_by_maxoverlap[ov]
        print(f"  max_overlap={ov}: {w:5d}/{t:5d}  ({100*w/t:.1f}%)")

    print("\n-- Stacker win rate BY SUM overlap across all 3 rivals (0..6, value crowding) --")
    for ov in sorted(stacker_trials_by_sumoverlap):
        w, t = stacker_win_by_sumoverlap[ov], stacker_trials_by_sumoverlap[ov]
        print(f"  sum_overlap={ov}: {w:5d}/{t:5d}  ({100*w/t:.1f}%)")


if __name__ == "__main__":
    main()
