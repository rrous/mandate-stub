"""
Mandate STUB v0 — rational policy family.
No degenerate bots (pure random / do-nothing) — every policy grabs positive-VB
targets when available and releases mismatched holdings. The only free parameter
is idle behaviour when nothing is currently worth taking: explore vs. stack power.
"""
from entities import MAX_POWER, N_VALUES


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
        if pl.owner is not None:
            incumbent_power = pl.marker_power
        elif pl.commander is not None:
            incumbent_power = pl.commander.power  # guarded: fight the neutral Commander
        else:
            incumbent_power = -1
        if commander.power > incumbent_power:  # ties favour incumbent -> not beatable
            out.append((pl, matches))
    out.sort(key=lambda t: -t[1])
    return out


def _known_guarded_planets(player, game):
    """Known Planets still holding their neutral 'Commander' feature, unowned."""
    return [pl for pl in game.planets
            if pl.known_to(player.idx) and pl.owner is None and pl.commander is not None]


def _hidden_jackpot_exists(player, game):
    """True if a Planet not yet known to this player could still be a genuine
    2VB match for their *current* identity (both Commander-values match) --
    i.e. there's a concrete reason to keep exploring, not just idle curiosity.
    A single Commander can never 2-match (a Planet's two Values are always
    distinct), so this is only live once a player has recruited a 2nd."""
    if len(player.commanders) < 2:
        return False
    values = {c.value for c in player.commanders}
    if len(values) == 2:
        jackpot_pairs = {frozenset(values)}  # the one exact-pair Planet
    else:
        (v,) = values  # double commitment: any Planet containing v is a 2VB hit
        jackpot_pairs = {frozenset((v, other)) for other in range(N_VALUES) if other != v}
    return any(frozenset(pl.values) in jackpot_pairs and not pl.known_to(player.idx)
               for pl in game.planets)


def make_rational_policy(explore_bias):
    """explore_bias in [0,1]: probability of exploring vs. stacking power when idle."""
    def policy(player, commander, game, rng):
        mism = _mismatched_own(player, game)
        if mism:
            return "withdraw", rng.choice(mism).id

        # Recruiting a known guarded Planet is (near-)strictly better than fighting
        # for it whenever there's a roster slot free: guaranteed (no Power check)
        # vs. conditional, and it gains a permanent 2nd Commander (more actions/
        # round, more scoring surface) on top of the same Planet capture. So a
        # rational bot with room always recruits over fighting; fighting a guarded
        # Planet only happens once the roster is full (via _positive_beatable_targets
        # below, which treats the guardian's Power as its defense).
        if len(player.commanders) < 2:
            guarded = _known_guarded_planets(player, game)
            if guarded:
                return "recruit", rng.choice(guarded).id

        targets = _positive_beatable_targets(player, commander, game)
        if targets:
            return "send", targets[0][0].id

        unrevealed = _unrevealed_planets(player, game)
        own = _own_planets(player, game)
        can_explore = bool(unrevealed)
        can_power = commander.power < MAX_POWER
        can_stack_planet = bool(own)

        # A still-hidden 2VB (both-Values-match) Planet is worth a certain look,
        # not just an explore_bias roll -- overrides the idle bias, not the
        # mismatch/recruit/send priorities above it.
        jackpot_pending = can_explore and _hidden_jackpot_exists(player, game)

        if can_explore and (jackpot_pending or rng.random() < explore_bias
                             or not (can_power or can_stack_planet)):
            return "explore", rng.choice(unrevealed).id
        if can_power:
            return "strengthen_home", None
        if can_stack_planet:
            return "strengthen_planet", rng.choice(own).id
        return "strengthen_home", None  # no-op fallback (capped, nothing else to do)

    return policy


def generic_policy(player, game, rng):
    """Generic (no-Commander) action slot from owned-planet bonus: explore,
    strengthen_planet, or withdraw (send/recruit need Commander identity;
    generic explore only peeks, never occupies)."""
    mism = _mismatched_own(player, game)
    if mism:
        return "withdraw", rng.choice(mism).id
    unrevealed = _unrevealed_planets(player, game)
    own = _own_planets(player, game)
    jackpot_pending = bool(unrevealed) and _hidden_jackpot_exists(player, game)
    if unrevealed and (jackpot_pending or not own or rng.random() < 0.5):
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
