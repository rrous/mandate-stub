import random
from collections import Counter
from policies_rational import POLICIES, generic_policy
from engine import run_game, Config

N_TRIALS = 1500
POLICY_NAMES = list(POLICIES.keys())  # explorer, lean_explore, lean_stack, stacker


def run_sweep_cell(marker_defense_power, actions_divisor, planet_power_cap=None, seed=1, n=N_TRIALS):
    master_rng = random.Random(seed)
    win_by_policy = Counter()
    win_by_seat = Counter()
    rounds_list = []
    max_rounds_hits = 0  # games that hit the MAX_ROUNDS safety cap (unrelated to planet_power_cap)
    captures_free = 0
    captures_contested = 0
    power_cap_hit_games = 0   # games where planet_power_cap clamped at least one marker_power set
    power_cap_hit_total = 0   # summed across all games (0 whenever planet_power_cap is None)
    cfg = Config(marker_defense_power=marker_defense_power, actions_divisor=actions_divisor,
                 planet_power_cap=planet_power_cap)

    for _ in range(n):
        rng = random.Random(master_rng.randrange(1 << 30))
        perm = POLICY_NAMES[:]
        rng.shuffle(perm)
        policies_by_idx = {i: POLICIES[perm[i]] for i in range(4)}
        game = run_game(rng, policies_by_idx, config=cfg, generic_policy=generic_policy,
                         record_captures=True)
        rounds_list.append(game.rounds_played)
        if game.end_reason == "max_rounds_cap":
            max_rounds_hits += 1
        if game.winner is not None:
            win_by_policy[perm[game.winner]] += 1
            win_by_seat[game.winner] += 1
        for e in game.capture_log:
            if e["contested"]:
                captures_contested += 1
            else:
                captures_free += 1
        if game.cap_hit_count > 0:
            power_cap_hit_games += 1
        power_cap_hit_total += game.cap_hit_count

    breakdown = {k: round(100 * win_by_policy[k] / n, 1) for k in POLICY_NAMES}
    seat_breakdown = {i: round(100 * win_by_seat[i] / n, 1) for i in range(4)}
    return {
        "breakdown": breakdown,
        "spread": round(max(breakdown.values()) - min(breakdown.values()), 1),
        "seat_breakdown": seat_breakdown,
        "mean_rounds": sum(rounds_list) / len(rounds_list),
        "max_rounds_cap_pct": 100 * max_rounds_hits / n,
        "captures_free": captures_free,
        "captures_contested": captures_contested,
        "power_cap_hit_games_pct": 100 * power_cap_hit_games / n,
        "power_cap_hit_per_game": round(power_cap_hit_total / n, 2),
    }


def main():
    print(f"=== Rational policy family, N={N_TRIALS} ===\n")
    r = run_sweep_cell(None, None)
    print(f"BASELINE: {r['breakdown']}  spread={r['spread']}pp")
    print(f"  seat: {r['seat_breakdown']}")
    print(f"  mean_rounds={r['mean_rounds']:.1f}  max_rounds_cap={r['max_rounds_cap_pct']:.1f}%\n")

    print("MARKER DEFENSE POWER sweep:")
    for mdp in [1, 2]:
        r = run_sweep_cell(mdp, None)
        print(f"  mdp={mdp}: {r['breakdown']}  spread={r['spread']}pp  mean_rounds={r['mean_rounds']:.1f}  "
              f"max_rounds_cap={r['max_rounds_cap_pct']:.1f}%")

    print("\nACTIONS PER N PLANETS sweep:")
    for div in [4, 3, 2]:
        r = run_sweep_cell(None, div)
        print(f"  div={div}: {r['breakdown']}  spread={r['spread']}pp  mean_rounds={r['mean_rounds']:.1f}  "
              f"max_rounds_cap={r['max_rounds_cap_pct']:.1f}%")

    print("\nPLANET POWER CAP sweep:")
    for cap in [2, 3, 5]:
        r = run_sweep_cell(None, None, planet_power_cap=cap)
        print(f"  cap={cap}: {r['breakdown']}  spread={r['spread']}pp  mean_rounds={r['mean_rounds']:.1f}  "
              f"max_rounds_cap={r['max_rounds_cap_pct']:.1f}%  "
              f"captures free/contested={r['captures_free']}/{r['captures_contested']}  "
              f"cap_hit={r['power_cap_hit_games_pct']:.1f}% of games "
              f"({r['power_cap_hit_per_game']}/game)")

    print("\nPLANET POWER CAP x MARKER DEFENSE POWER=1 (combination):")
    for cap in [2, 3, 5]:
        r = run_sweep_cell(1, None, planet_power_cap=cap)
        print(f"  mdp=1, cap={cap}: {r['breakdown']}  spread={r['spread']}pp  "
              f"mean_rounds={r['mean_rounds']:.1f}  max_rounds_cap={r['max_rounds_cap_pct']:.1f}%  "
              f"captures free/contested={r['captures_free']}/{r['captures_contested']}  "
              f"cap_hit={r['power_cap_hit_games_pct']:.1f}% of games "
              f"({r['power_cap_hit_per_game']}/game)")


if __name__ == "__main__":
    main()
