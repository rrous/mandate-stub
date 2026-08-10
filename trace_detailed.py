import random
from policies_rational import POLICIES, generic_policy
from engine import new_game, run_round, Config

SEAT_POLICY = ["explorer", "lean_explore", "lean_stack", "stacker"]
VALUE_NAMES = ["A", "B", "C", "D", "E", "F"]  # 6 abstract Hodnoty, for readability


def vname(v):
    return VALUE_NAMES[v]


def trace_detailed(seed, config=None, max_rounds=8):
    rng = random.Random(seed)
    game = new_game(rng, config=config or Config())
    game.action_log = []
    game.capture_log = []
    policies_by_idx = {i: POLICIES[SEAT_POLICY[i]] for i in range(4)}

    print("=== Hráči: identita (Hodnoty obou Velitelů) ===")
    for p in game.players:
        idv = sorted(p.identity_values())
        print(f"  P{p.idx} [{SEAT_POLICY[p.idx]}]: {[vname(v) for v in idv]}  "
              f"(Velitelé power={[c.power for c in p.commanders]})")

    for r in range(max_rounds):
        if game.ended:
            break
        vb_before = {p.idx: p.vb for p in game.players}
        log_start = len(game.action_log)
        run_round(game, policies_by_idx, generic_policy=generic_policy)

        print(f"\n--- Kolo {r} ---")
        print("Akce:")
        for e in game.action_log[log_start:]:
            pol = SEAT_POLICY[e['player']]
            cp = f"pow={e['commander_power']}" if e['commander_power'] is not None else "generic"
            tgt = f"planet {e['target']}" if e['target'] is not None else "-"
            print(f"  P{e['player']}[{pol}] {cp:>10s}  {e['action']:<18s} -> {tgt}")

        print("Deska (jen obsazené Planety):")
        owned = [pl for pl in game.planets if pl.owner is not None]
        owned.sort(key=lambda pl: pl.id)
        if not owned:
            print("  (žádná obsazená)")
        for pl in owned:
            vals = [vname(v) for v in pl.values]
            print(f"  Planeta {pl.id:2d} {vals}  vlastník=P{pl.owner}[{SEAT_POLICY[pl.owner]}]  "
                  f"marker_power={pl.marker_power} (base={pl.base_power_at_capture})")

        print("Hráči po vyhodnocení:")
        for p in game.players:
            delta = p.vb - vb_before[p.idx]
            mark = "" if p.alive else " [ELIMINOVÁN]"
            print(f"  P{p.idx}[{SEAT_POLICY[p.idx]}]: power={[c.power for c in p.commanders]}  "
                  f"ΔVB={delta:+d}  VB celkem={p.vb}{mark}")

    print(f"\n=== Konec: {game.end_reason}, vítěz P{game.winner} "
          f"({SEAT_POLICY[game.winner] if game.winner is not None else '-'}), "
          f"kolo {game.rounds_played} ===")


if __name__ == "__main__":
    trace_detailed(seed=7, max_rounds=8)
