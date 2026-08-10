import random
from policies_rational import POLICIES, generic_policy
from engine import new_game, run_round, Config

SEAT_POLICY = ["explorer", "lean_explore", "lean_stack", "stacker"]


def trace_game(seed, config=None, max_rounds=20):
    rng = random.Random(seed)
    game = new_game(rng, config=config or Config())
    game.capture_log = []
    policies_by_idx = {i: POLICIES[SEAT_POLICY[i]] for i in range(4)}

    header = f"{'rnd':>5} | " + " | ".join(
        f"{SEAT_POLICY[i][:14]:>14}(P/pl/vb)" for i in range(4)
    )
    print(header)
    print("-" * len(header))

    def print_row(label):
        row = f"{label:>5} | "
        cells = []
        for p in game.players:
            power = sum(c.power for c in p.commanders)
            owned = sum(1 for pl in game.planets if pl.owner == p.idx)
            mark = "" if p.alive else "X"
            cells.append(f"{power:>2}/{owned:>2}/{p.vb:>3}{mark}")
        row += " | ".join(f"{c:>21}" for c in cells)
        print(row)

    print_row("start")

    for r in range(max_rounds):
        if game.ended:
            break
        run_round(game, policies_by_idx, generic_policy=generic_policy)
        print_row(str(r))

    print(f"\nEnded: {game.end_reason}, winner seat {game.winner} "
          f"({SEAT_POLICY[game.winner] if game.winner is not None else '-'}), "
          f"round {game.rounds_played}")

    contested = sum(1 for e in game.capture_log if e["contested"])
    free = sum(1 for e in game.capture_log if not e["contested"])
    print(f"\nCaptures total: {len(game.capture_log)}  "
          f"(free/unowned: {free}, contested/took-from-someone: {contested})")

    by_policy_captures = {name: {"free": 0, "contested": 0} for name in SEAT_POLICY}
    for e in game.capture_log:
        name = SEAT_POLICY[e["new_owner"]]
        by_policy_captures[name]["contested" if e["contested"] else "free"] += 1
    print("\nCaptures by policy:")
    for name, d in by_policy_captures.items():
        print(f"  {name:20s} free={d['free']:3d}  contested={d['contested']:3d}")

    touched = len({e['planet'] for e in game.capture_log})
    total_planets = len(game.planets)
    print(f"\nDistinct planets ever owned by someone: {touched} / {total_planets} "
          f"({total_planets - touched} never claimed by anyone)")


if __name__ == "__main__":
    print("=== Trace: baseline (no levers) ===\n")
    trace_game(seed=7)
