"""
Mandate STUB v0 — entities.
6 Values, 12 Commanders (2 per Value), 30 Planets (each of the C(6,2)=15 unordered
value-pairs appears exactly twice). No map/geography — flat pool of Planets.
"""
from dataclasses import dataclass, field
from itertools import combinations
from typing import Optional

N_VALUES = 6
N_PLAYERS = 4
COMMANDERS_PER_PLAYER = 2
STARTING_POWER = 1
MAX_POWER = 10


@dataclass
class Commander:
    id: int
    value: int
    power: int = STARTING_POWER
    owner: Optional[int] = None  # player index, set at draft


@dataclass
class Planet:
    id: int
    values: tuple  # (v1, v2) unordered pair
    revealed_to: set = field(default_factory=set)   # player indices with private peek
    public: bool = False                             # forced-reveal (someone sent a commander)
    owner: Optional[int] = None                       # current marker owner (player idx)
    marker_power: int = 0
    base_power_at_capture: int = 0                    # marker_power value set at time of capture;
                                                        # anything above this is "invested surplus"

    def known_to(self, player_idx: int) -> bool:
        return self.public or player_idx in self.revealed_to


@dataclass
class Player:
    idx: int
    commanders: list  # 2 Commander objects
    vb: int = 0
    alive: bool = True  # False once vb < 0 -> eliminated from taking turns

    def identity_values(self) -> set:
        return {c.value for c in self.commanders}


def gen_commanders(rng) -> list:
    vals = []
    for v in range(N_VALUES):
        vals += [v, v]
    rng.shuffle(vals)
    return [Commander(id=i, value=vals[i]) for i in range(len(vals))]


def gen_planets(rng) -> list:
    pairs = list(combinations(range(N_VALUES), 2))  # 15 unique pairs, no duplication
    rng.shuffle(pairs)
    return [Planet(id=i, values=pairs[i]) for i in range(len(pairs))]


def draft(rng, commanders: list) -> list:
    """Deal 2 commanders to each of 4 players (8 of 12 used). No swap step (simplification)."""
    pool = commanders[:]
    rng.shuffle(pool)
    players = []
    for p in range(N_PLAYERS):
        hand = pool[p * 2:(p + 1) * 2]
        for c in hand:
            c.owner = p
        players.append(Player(idx=p, commanders=hand))
    return players


def score_planet_for_player(planet: Planet, player: Player) -> int:
    """VB contribution of one owned planet this round. Counted per Commander, not per
    unique Value — a player with two Commanders of the same Value gets 2 VB from a
    single-value match on that Value (double commitment), same as a genuine 2-value match."""
    matches = sum(1 for c in player.commanders if c.value in planet.values)
    if matches == 2:
        return 2
    if matches == 1:
        return 1
    return -1
