import random
from collections import Counter
from policies_rational import POLICIES, generic_policy
from engine import run_game, Config

N_TRIALS = 1500
POLICY_NAMES = list(POLICIES.keys())  # explorer, lean_explore, lean_stack, stacker


def run_sweep_cell(marker_defense_power, actions_divisor, seed=1, n=N_TRIALS):
    master_rng = random.Random(seed)
    win_by_policy = Counter()
    win_by_seat = Counter()
    rounds_list = []
    cap_hits = 0
    cfg = Config(marker_defense_power=marker_defense_power, actions_divisor=actions_divisor)

    for _ in range(n):
        rng = random.Random(master_rng.randrange(1 << 30))
        perm = POLICY_NAMES[:]
        rng.shuffle(perm)
        policies_by_idx = {i: POLICIES[perm[i]] for i in range(4)}
        game = run_game(rng, policies_by_idx, config=cfg, generic_policy=generic_policy)
        rounds_list.append(game.rounds_played)
        if game.end_reason == "max_rounds_cap":
            cap_hits += 1
        if game.winner is not None:
            win_by_policy[perm[game.winner]] += 1
            win_by_seat[game.winner] += 1

    breakdown = {k: round(100 * win_by_policy[k] / n, 1) for k in POLICY_NAMES}
    seat_breakdown = {i: round(100 * win_by_seat[i] / n, 1) for i in range(4)}
    return {
        "breakdown": breakdown,
        "seat_breakdown": seat_breakdown,
        "mean_rounds": sum(rounds_list) / len(rounds_list),
        "cap_hit_pct": 100 * cap_hits / n,
    }


def main():
    print(f"=== Rational policy family, N={N_TRIALS} ===\n")
    r = run_sweep_cell(None, None)
    print(f"BASELINE: {r['breakdown']}")
    print(f"  seat: {r['seat_breakdown']}")
    print(f"  mean_rounds={r['mean_rounds']:.1f}  cap_hit={r['cap_hit_pct']:.1f}%\n")

    print("MARKER DEFENSE POWER sweep:")
    for mdp in [1, 2]:
        r = run_sweep_cell(mdp, None)
        print(f"  mdp={mdp}: {r['breakdown']}  mean_rounds={r['mean_rounds']:.1f}  "
              f"cap_hit={r['cap_hit_pct']:.1f}%")

    print("\nACTIONS PER N PLANETS sweep:")
    for div in [4, 3, 2]:
        r = run_sweep_cell(None, div)
        print(f"  div={div}: {r['breakdown']}  mean_rounds={r['mean_rounds']:.1f}  "
              f"cap_hit={r['cap_hit_pct']:.1f}%")


if __name__ == "__main__":
    main()
