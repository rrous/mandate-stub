"""
Mandate STUB v0 — engine. One game = repeated rounds until race-to-X or elimination floor.
No coalitions modeled (per current scope).
"""
from dataclasses import dataclass, field
from entities import (gen_commanders, gen_planets, draft, seed_planet_commanders,
                       score_planet_for_player, N_PLAYERS, MAX_POWER)

VP_TARGET = 15
MAX_ROUNDS = 60  # safety cap; hitting this is logged as an anomaly, not a real ending


@dataclass
class Config:
    marker_defense_power: int = None  # None = legacy: marker_power = capturing commander's power
    actions_divisor: int = None       # None = off; else +1 generic action per N owned planets (floor)
    planet_power_cap: int = None      # None = off (cap = MAX_POWER, i.e. no extra ceiling); else a
                                       # Planet's marker_power can never exceed this, regardless of
                                       # source (capture value or repeated strengthen_planet) --
                                       # candidate #4, see STATUS.md


@dataclass
class Game:
    rng: object
    planets: list
    players: list
    config: Config = field(default_factory=Config)
    round_no: int = 0
    pending: dict = field(default_factory=dict)  # planet_id -> list[(player_idx, power)]
    ended: bool = False
    winner: int = None
    end_reason: str = None
    rounds_played: int = 0
    cap_hit_count: int = 0  # times planet_power_cap actually clamped a marker_power assignment
                             # (no-op / always 0 when planet_power_cap is None)

    def alive_players(self):
        return [p for p in self.players if p.alive]


def new_game(rng, config=None):
    commanders = gen_commanders(rng)
    planets = gen_planets(rng)
    players, leftover = draft(rng, commanders)
    seed_planet_commanders(rng, planets, leftover)
    return Game(rng=rng, planets=planets, players=players, config=config or Config())


def _set_marker_power(game, pl, raw_value):
    """Sets pl.marker_power to raw_value, clamped at Config.planet_power_cap (or MAX_POWER
    if the lever is off). A Planet's held Power is capped 'regardless of source' -- both a
    capture value (commander/defense power at time of capture) and repeated strengthen_planet
    bumps go through here."""
    cap = game.config.planet_power_cap if game.config.planet_power_cap is not None else MAX_POWER
    if raw_value > cap:
        game.cap_hit_count += 1
    pl.marker_power = min(raw_value, cap)


def _return_power_home(game, player_idx, amount):
    if amount <= 0:
        return
    player = game.players[player_idx]
    remaining = amount
    for c in sorted(player.commanders, key=lambda c: c.power):
        if remaining <= 0:
            break
        space = MAX_POWER - c.power
        add = min(space, remaining)
        c.power += add
        remaining -= add


def _apply_action(game, player, commander, action, target_id):
    if hasattr(game, "action_log"):
        game.action_log.append({
            "round": game.round_no, "player": player.idx,
            "commander_power": commander.power if commander is not None else None,
            "action": action, "target": target_id,
        })
    if action == "explore":
        pl = game.planets[target_id]
        if pl.owner is None and pl.commander is None and commander is not None:
            # unclaimed, unguarded planet: a Commander's explore doubles as a direct
            # occupation bid, resolved through the same pending/evaluation pipeline
            # as 'send' (so a same-round tie between two explorers still contests
            # properly). Generic bonus explores (no Commander identity) never
            # occupy, only peek. A guarded planet (Commander feature) never gets
            # auto-occupied this way either -- taking it needs 'recruit' or 'send'.
            pl.public = True
            game.pending.setdefault(target_id, []).append((player.idx, commander.power))
        else:
            pl.revealed_to.add(player.idx)  # guarded / already held / no Commander -> peek only
    elif action == "strengthen_home":
        commander.power = min(commander.power + 1, MAX_POWER)
    elif action == "send":
        pl = game.planets[target_id]
        pl.public = True  # sending forces public reveal
        game.pending.setdefault(target_id, []).append((player.idx, commander.power))
    elif action == "recruit":
        # Free (no Power check) claim of a Planet's neutral Commander feature, if
        # the player still has a roster slot (<2). Resolves immediately (first
        # mover in turn order wins a same-round collision), unlike 'send' captures
        # which are deferred and contested by Power. Recruiting also captures the
        # Planet itself (Commander joins the roster, the Planet gets a marker).
        pl = game.planets[target_id]
        if pl.owner is None and pl.commander is not None and len(player.commanders) < 2:
            guardian = pl.commander
            guardian.owner = player.idx
            player.commanders.append(guardian)
            pl.commander = None
            pl.owner = player.idx
            pl.public = True
            raw = game.config.marker_defense_power if game.config.marker_defense_power is not None \
                else commander.power
            _set_marker_power(game, pl, raw)
            pl.base_power_at_capture = pl.marker_power
            if hasattr(game, "capture_log"):
                game.capture_log.append({
                    "round": game.round_no, "planet": target_id, "new_owner": player.idx,
                    "old_owner": None, "contested": False, "power_used": commander.power,
                    "recruited": True, "defeated_guardian": False,
                })
    elif action == "withdraw":
        pl = game.planets[target_id]
        if pl.owner == player.idx:
            surplus = max(0, pl.marker_power - pl.base_power_at_capture)
            _return_power_home(game, player.idx, surplus)
            pl.owner = None
            pl.marker_power = 0
            pl.base_power_at_capture = 0
    elif action == "strengthen_planet":
        pl = game.planets[target_id]
        if pl.owner == player.idx:
            _set_marker_power(game, pl, pl.marker_power + 1)


def _resolve_evaluation(game):
    for pid, arrivals in game.pending.items():
        pl = game.planets[pid]
        incumbent_owner = pl.owner
        if incumbent_owner is not None:
            incumbent_power = pl.marker_power
        elif pl.commander is not None:
            incumbent_power = pl.commander.power  # neutral guardian defends like an incumbent
        else:
            incumbent_power = -1
        # collapse a player's own multiple arrivals at the same planet (never a self-tie)
        by_player = {}
        for idx, p in arrivals:
            by_player[idx] = max(by_player.get(idx, -1), p)
        arrivals = list(by_player.items())
        # best among newcomers
        best_power = max(p for _, p in arrivals)
        top = [(idx, p) for idx, p in arrivals if p == best_power]
        if incumbent_power >= best_power:
            pass  # incumbent defends (covers "no incumbent, nobody beats -1" trivial case too)
        elif len(top) == 1:
            new_owner, new_power = top[0]
            if incumbent_owner is not None:
                surplus = max(0, pl.marker_power - pl.base_power_at_capture)
                _return_power_home(game, incumbent_owner, surplus)
            was_contested = incumbent_owner is not None
            defeated_guardian = incumbent_owner is None and pl.commander is not None
            pl.owner = new_owner
            if defeated_guardian:
                pl.commander = None  # lost the fight -> removed from the game (not recruited)
            raw = game.config.marker_defense_power if game.config.marker_defense_power is not None \
                else new_power
            _set_marker_power(game, pl, raw)
            pl.base_power_at_capture = pl.marker_power
            if hasattr(game, "capture_log"):
                game.capture_log.append({
                    "round": game.round_no, "planet": pid, "new_owner": new_owner,
                    "old_owner": incumbent_owner, "contested": was_contested,
                    "power_used": new_power,
                    "recruited": False, "defeated_guardian": defeated_guardian,
                })
        else:
            pass  # tie among newcomers exceeding incumbent -> contest fails, no change
    game.pending = {}


def _score_round(game):
    for player in game.players:
        if not player.alive:
            continue
        owned = [pl for pl in game.planets if pl.owner == player.idx]
        gained = sum(score_planet_for_player(pl, player) for pl in owned)
        player.vb += gained


def _turn_order_for_round(game):
    alive = game.alive_players()
    if game.round_no == 0:
        start = game.rng.randrange(len(alive))
        order = alive[start:] + alive[:start]
    else:
        order = sorted(alive, key=lambda p: (-p.vb, p.idx))
    seq = order + list(reversed(order))
    return seq


def _extra_action_counts(game):
    """Generic (non-Commander) action slots this round, from owned planets at round start."""
    if not game.config.actions_divisor:
        return {p.idx: 0 for p in game.players}
    counts = {}
    for player in game.players:
        if not player.alive:
            continue
        owned = sum(1 for pl in game.planets if pl.owner == player.idx)
        counts[player.idx] = owned // game.config.actions_divisor
    return counts


def run_round(game, policies, generic_policy=None):
    """policies: dict player_idx -> callable(player, commander, game, rng)
    generic_policy: callable(player, game, rng) -> (action, target), restricted to
    'explore'/'strengthen_planet'/'withdraw' (actions needing no Commander identity;
    generic explore only peeks, never occupies)."""
    seq = _turn_order_for_round(game)
    used = {p.idx: 0 for p in game.players}
    for player in seq:
        ci = used[player.idx]
        if ci >= len(player.commanders):
            continue
        commander = player.commanders[ci]
        used[player.idx] += 1
        policy = policies[player.idx]
        action, target = policy(player, commander, game, game.rng)
        _apply_action(game, player, commander, action, target)

    if generic_policy is not None:
        extra = _extra_action_counts(game)
        remaining = dict(extra)
        order = [p for p in seq[:len(seq) // 2]]  # this round's starting order, no reversal
        while any(v > 0 for v in remaining.values()):
            for player in order:
                if remaining.get(player.idx, 0) <= 0:
                    continue
                action, target = generic_policy(player, game, game.rng)
                if action is not None:
                    _apply_action(game, player, None, action, target)
                remaining[player.idx] -= 1

    _resolve_evaluation(game)
    _score_round(game)

    for player in game.players:
        if player.alive and player.vb < 0:
            player.alive = False

    alive = game.alive_players()
    if any(p.vb >= VP_TARGET for p in alive):
        game.ended = True
        best = max(alive, key=lambda p: p.vb)
        game.winner = best.idx
        game.end_reason = "race_to_target"
    elif len(alive) <= 1:
        game.ended = True
        game.winner = alive[0].idx if alive else None
        game.end_reason = "last_standing" if alive else "all_eliminated"

    game.round_no += 1
    game.rounds_played = game.round_no


def run_game(rng, policies_by_idx, config=None, generic_policy=None,
             record_captures=False, record_actions=False):
    """record_captures/record_actions: opt in to populating game.capture_log /
    game.action_log (see _apply_action / _resolve_evaluation's hasattr checks) for
    later persistence -- e.g. via simlog.py / run_sim_logged.py. Both default off,
    so existing callers are unaffected."""
    game = new_game(rng, config=config)
    if record_captures or record_actions:
        game.capture_log = []
    if record_actions:
        game.action_log = []
    while not game.ended and game.round_no < MAX_ROUNDS:
        run_round(game, policies_by_idx, generic_policy=generic_policy)
    if not game.ended:
        game.end_reason = "max_rounds_cap"
        best = max(game.players, key=lambda p: p.vb)
        game.winner = best.idx
    return game
