"""
Mandate STUB v0 — rational policy family.
No degenerate bots (pure random / do-nothing) — every policy grabs positive-VB
targets when available and releases mismatched holdings. The only free parameter
is idle behaviour when nothing is currently worth taking: explore vs. stack power.
"""
from entities import MAX_POWER


def _unrevealed_planets(player, game):
    return [pl for pl in game.planets if not pl.known_to(player.idx)]


def _own_planets(player, game):
    return [pl for pl in game.planets if pl.owner == player.idx]


def _mismatched_own(player, game):
    return [pl for pl in _own_planets(player, game)
            if sum(1 for c in player.commanders if c.value in pl.values) == 0]


def _positive_beatable_targets(player, commander, game):
    out = []
    for pl in game.planets:
        if not pl.known_to(player.idx) or pl.owner == player.idx:
            continue
        matches = sum(1 for c in player.commanders if c.value in pl.values)
        if matches == 0:
            continue
        incumbent_power = pl.marker_power if pl.owner is not None else -1
        if commander.power > incumbent_power:  # ties favour incumbent -> not beatable
            out.append((pl, matches))
    out.sort(key=lambda t: -t[1])
    return out


def make_rational_policy(explore_bias):
    """explore_bias in [0,1]: probability of exploring vs. stacking power when idle."""
    def policy(player, commander, game, rng):
        mism = _mismatched_own(player, game)
        if mism:
            return "withdraw", rng.choice(mism).id

        targets = _positive_beatable_targets(player, commander, game)
        if targets:
            return "send", targets[0][0].id

        unrevealed = _unrevealed_planets(player, game)
        own = _own_planets(player, game)
        can_explore = bool(unrevealed)
        can_power = commander.power < MAX_POWER
        can_stack_planet = bool(own)

        if can_explore and (rng.random() < explore_bias or not (can_power or can_stack_planet)):
            return "explore", rng.choice(unrevealed).id
        if can_power:
            return "strengthen_home", None
        if can_stack_planet:
            return "strengthen_planet", rng.choice(own).id
        return "strengthen_home", None  # no-op fallback (capped, nothing else to do)

    return policy


def generic_policy(player, game, rng):
    """Generic (no-Commander) action slot from owned-planet bonus: explore or
    strengthen_planet only (withdraw/send need Commander identity)."""
    mism = _mismatched_own(player, game)
    if mism:
        return "withdraw", rng.choice(mism).id
    unrevealed = _unrevealed_planets(player, game)
    own = _own_planets(player, game)
    if unrevealed and (not own or rng.random() < 0.5):
        return "explore", rng.choice(unrevealed).id
    if own:
        return "strengthen_planet", rng.choice(own).id
    return None, None


POLICIES = {
    "explorer": make_rational_policy(explore_bias=0.85),
    "lean_explore": make_rational_policy(explore_bias=0.60),
    "lean_stack": make_rational_policy(explore_bias=0.35),
    "stacker": make_rational_policy(explore_bias=0.15),
}
