# Mandate STUB v0 — Status

Living document. Update this whenever a rule changes or a new simulation
result comes in. Don't just prose-summarize — keep the tables current.

## Confirmed ruleset

- **Setup**: 6 abstract Values, 12 Commanders (2 per Value), 15 Planets
  (every unique 2-Value combination exactly once, no duplicates). Draft: 2
  random Commanders per player (8 of 12 used), one swap allowed by the real
  rules (not modeled in bots — stated simplification).
- **Identity & scoring**: a player's identity = the Values of both drafted
  Commanders, counted **per Commander, not deduplicated**. Two Commanders
  of the same Value = 2 VB from a single-Value planet match ("double
  commitment" scores like a full 2-Value match). VB per held Planet, per
  round: 2 (both Commander-values match), 1 (one matches), −1 (neither).
  **Cumulative**: recomputed every round for all currently-held Planets,
  not a one-time award.
- **Round structure**: 2 actions/player/round (1 per Commander). Turn
  order: round 1 = random seat + clockwise; round 2+ = descending current
  VB (ties broken by seat index — known minor artifact, see Open
  Questions). Within a round: snake order, e.g. [P0,P1,P2,P3,P3,P2,P1,P0].
- **Actions** (1 per Commander-turn): explore (on an unclaimed Planet: a
  Commander's explore now directly bids to occupy it, resolved through the
  same pending/evaluation pipeline as `send` — so a same-round collision
  between two explorers still contests properly; on a Planet someone
  already holds: private peek only, contesting it still requires `send`),
  send (move to a Planet — forces public reveal if hidden), strengthen_home
  (+1 Commander Power, cap 10), withdraw (remove own marker),
  strengthen_planet (+1 marker Power, no Commander needed). Optional
  generic bonus actions (`Config.actions_divisor`) grant floor(owned/N)
  extra explore/strengthen_planet/withdraw slots — tested, no meaningful
  effect, low priority to revisit. Generic (Commander-less) explore never
  occupies, only peeks — occupation is Commander-only by rule text.
- **Combat**: strict overpower to take a Planet; ties always favour the
  current owner. A tie among new arrivals with no owner beating them = the
  contest fails, nobody takes it. Commander Power is **never consumed** —
  Commanders always return home after evaluation, win or lose, ready to
  act again next round.
- **Marker defense**: `Config.marker_defense_power` optionally sets a
  constant defense value on capture (independent of the capturing
  Commander's Power). Default off (None = legacy: marker_power = capturing
  Commander's Power). Tested at 1: narrows the dominant-strategy win-rate
  spread meaningfully (see below) — promising, not yet made default.
- **Invested-surplus-returns-home**: on capture or voluntary withdrawal,
  only the *base* defense value present at moment of capture is lost. Any
  power added afterwards via `strengthen_planet` (tracked via
  `Planet.base_power_at_capture`) returns to the losing/withdrawing
  player's weakest Commander (capped at 10). Rarely exercised in practice
  — bots almost never choose `strengthen_planet` while free Planets exist.
- **Termination**: race-to-15 VB (game ends after the round someone
  crosses it), OR a player's VB drops below 0 → eliminated from taking
  turns (markers stay on board, still capturable). MAX_ROUNDS=60 safety
  cap (~4% of games hit it in baseline — anomaly to watch, not a real
  ending).
- **Engine bug fixed**: a player's own two Commanders sent to the same
  unclaimed Planet in the same round used to self-cancel (treated as a tie
  between "rivals" who were the same player). Fixed by deduplicating
  arrivals per player before computing the evaluation winner.

## Z1–Z13 assessment (current)

| # | Principle | Status | Evidence |
|---|---|---|---|
| Z1 | Turn-order fairness | ⚠️ probably OK, thin evidence | Seat win-rate spread ~22–29% on one 1500-trial run with rational bots — looked flat, but not re-verified after the per-Commander scoring fix. Known tie-break artifact: round 2+ ties broken by seat idx (favours low idx), should be randomized. |
| Z2 | No dominant strategy | ❌ **VIOLATED, narrowing** | `stacker` still strongest but spread narrowed after explore-direct-occupation (see below): 37.5→33.3% vs 12.5→16.7% for `explorer`, N=1500. Still the live open problem, not resolved. |
| Z3 | Every choice matters | not yet tested | No Sobol-index or sensitivity analysis run yet. |
| Z4 | Draws rare | not yet cleanly tested | Early proxy metric (~10% "ties at max VB") was too broad (counted eliminated players); needs a real definition before trusting a number. |
| Z5 | Mutual influence | partial by construction | Competition for shared Planets exists (contested captures observed, e.g. 6/16 in one traced game). "Benefit for others" (Z5c) deliberately left emergent/social (Roman's Diplomacy comparison), not mechanical — confirmed NOT visible to bots in simulation, C-class only. |
| Z6 | Skill wins, not always | untested | No skill-differentiated bot exists yet (all 4 current policies are "equally skilled", differing only in one bias parameter). |
| Z7 | Every game differs | plausible, untested | Random draft + planet shuffle gives per-game variance; not measured directly (e.g. no "does the winning policy change with the specific draw" analysis yet). |
| Z8 | Structural end | ✅ with acknowledged debt (growing) | Two structural boundaries (race-to-15, elimination <0) plus a 60-round safety cap (fallback, not the intended ending). Cap-hit rate jumped 4.3%→16.1% after explore-direct-occupation (see below) — not treated as a blocker: ending/convergence is expected to keep moving as more rules land, per Roman. Revisit once the ruleset stabilizes. |
| Z9 | Kingmaking priced, not free | plausible | Ties favour incumbent (raises cost of a weak player flipping a planet zero-risk); eliminated players' markers stay as neutral obstacles, not weapons. Not stress-tested via counterfactual sweep. |
| Z10 | Randomness before decisions | ✅ | No dice; only randomness is draft + planet shuffle + explore targeting, all pre-decision. |
| Z11 | Few rules, real depth | ✅ so far | 5 actions, 1 combat rule, 1 scoring rule. No exceptions layered on yet. |
| Z12 | No snowball / suspense to the end | ❌ tied to Z2 | Same mechanism as Z2 — Power is free and permanent, so an early lead compounds. Not yet measured with a proper "suspense profile" (P(winner) over rounds). |
| Z13 | Nothing free | ✅ | Single currency (the Commander-turn); explore/withdraw/strengthen all cost the same scarce action. |

## Open problem: Z2/Z12 (dominant strategy)

**Diagnosis** (confident, trace-backed): the win is not about combat, and
not about which Values a player holds — a dedicated overlap analysis found
stacker's win rate flat (~35–40%) regardless of Value-overlap with rivals
(`run_sim_v4_overlap.py`). The real mechanism: Commander Power is free,
permanent, and non-decaying, so patient buildup has near-zero opportunity
cost and a late strike sweeps disproportionate value in one commit. Most
captures are of *free* Planets, not stolen ones, so defense mechanics
matter less than expected.

**Tested, kept**: `marker_defense_power=1` — narrows spread from ~26pp to
~8pp. Not yet default.
**Tested, kept**: explore direct-occupation of unclaimed Planets (see
Confirmed ruleset) — N=1500, baseline cell: win rate spread 25pp→16.6pp
(`stacker` 37.5%→33.3%, `explorer` 12.5%→16.7%, `lean_explore`
21.1%→22.6%, `lean_stack` 28.9%→27.4%). Structural fix (changes what
`explore` does), not calibration. Side effect, accepted for now: mean
game length 10.6→16.3 rounds, 60-round cap-hit 4.3%→16.1% — Roman's call:
not a blocker, ending/convergence will keep moving as more rules land.
**Tested, rejected**: `actions_divisor` (extra actions per owned Planet) —
no effect, slightly counterproductive at low divisors (rewards the
snowball rather than countering it).
**Not yet tested** (candidates, pick one next):
1. Power decay if a Commander isn't sent within N rounds.
2. Escalating cost for repeated `strengthen_home` (first bump cheap,
   further bumps cost more than 1 action).
3. Lower VP_TARGET relative to typical game length, so patient buildup
   eats a bigger fraction of the game.

## Open questions / known artifacts (not yet decided)

- Round 2+ turn-order tie-break uses seat idx (favours low idx) — should
  probably be randomized before trusting any Z1 measurement.
- Z4 (draw rate) needs a real metric, not the current overbroad proxy.
- Game length / 60-round cap-hit rate rose sharply after explore-direct-
  occupation (4.3%→16.1%) — explicitly deprioritized per Roman: ending and
  convergence are expected to shift a lot more as the ruleset develops, not
  worth chasing yet. Revisit once the ruleset is closer to stable.
- Z3, Z6, Z7 have no simulation evidence yet at all.
