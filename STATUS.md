# Mandate STUB v0 — Status

Living document. Update this whenever a rule changes or a new simulation
result comes in. Don't just prose-summarize — keep the tables current.

## Confirmed ruleset

- **Setup**: 6 abstract Values, 12 Commanders (2 per Value), 15 Planets
  (every unique 2-Value combination exactly once, no duplicates). Draft: 1
  random Commander per player at start (4 of 12 used) — only that Commander
  scores VB until a second is recruited (see Planet-Commander feature,
  below). One swap allowed by the real rules for the drafted Commander (not
  modeled in bots — stated simplification).
- **Planet feature — Commander (first of the future Planet-feature family;
  others like extra Power/actions/defense are not modeled yet)**: the other
  8 Commanders are seeded one each onto 8 of the 15 Planets at game start
  (random, no duplicates); the remaining 7 Planets get no feature. Hidden
  until explored, same channel as Planet Values (`revealed_to`/`known_to`,
  per-player secret, not broadcast). A player can **recruit** a Planet's
  Commander (new action, needs a free roster slot — hard cap 2/player):
  free, no Power check, resolves immediately (first mover in turn order
  wins a same-round collision, unlike `send` which is deferred/contested).
  Success = the neutral Commander joins the roster (their Value scores from
  then on) **and** the Planet is captured in the same action, normal
  marker/base_power_at_capture. Alternatively a guarded Planet can be
  attacked via `send` instead — required once the roster is full (2/2),
  optional otherwise (a player may choose to fight rather than recruit).
  Combat is the normal strict-overpower/ties-favour-defender rule, with the
  neutral Commander's own Power (always 1 — he never acts, never grows) as
  the defense value; a defeated guardian is **removed from the game**, not
  captured or recruited by the winner. `explore` on a guarded Planet is
  peek-only, never auto-occupies (unlike a plain unclaimed Planet) —
  taking it needs `recruit` or `send`.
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
- **Actions** (1 per Commander-turn): explore (on an unclaimed, unguarded
  Planet: a Commander's explore directly bids to occupy it, resolved
  through the same pending/evaluation pipeline as `send` — so a same-round
  collision between two explorers still contests properly; on a Planet
  someone already holds, or a Planet with a Commander feature: private
  peek only, taking it needs `send`/`recruit`), send (move to a Planet —
  forces public reveal if hidden; against a guarded Planet, fights the
  neutral Commander's own Power), recruit (claim a known guarded Planet's
  Commander + the Planet itself, free but needs a roster slot — see Planet
  feature above), strengthen_home (+1 Commander Power, cap 10), withdraw
  (remove own marker), strengthen_planet (+1 marker Power, no Commander
  needed). Optional generic bonus actions (`Config.actions_divisor`) grant
  floor(owned/N) extra explore/strengthen_planet/withdraw slots — tested,
  no meaningful effect, low priority to revisit. Generic (Commander-less)
  explore never occupies, only peeks — occupation is Commander-only by
  rule text; `recruit` is Commander-only too (not offered as a generic
  action).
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
- **Planet Power cap**: `Config.planet_power_cap` optionally sets a hard
  ceiling on a Planet's `marker_power`, from any source (capture or
  repeated `strengthen_planet`). Default off (None = ceiling is
  `MAX_POWER`=10, i.e. no extra limit beyond the existing one). Tested at
  {2,3,5}: little effect on its own (see Open problem below) — kept in the
  engine as a general lever, not recommended as the way to reach the
  `marker_defense_power=1` effect.
- **Bot policy for recruit-vs-fight**: rational bots always recruit a known
  guarded Planet over fighting for it whenever they have a free roster slot
  — recruit is (near-)strictly better (guaranteed vs. Power-conditional,
  plus a permanent 2nd Commander = more actions/round on top of the same
  Planet capture). Fighting a guarded Planet only happens once the roster
  is full. The engine supports choosing to fight with a free slot too
  (per Roman — a future smarter/adversarial bot or human could prefer it),
  but no current policy does.
- **Bot policy for idle exploration (jackpot-seeking)**: when a player has 2
  Commanders and a Planet that would score a genuine 2VB (both Commander-
  Values match — either the exact matching pair, or any of the 5 Planets
  containing the shared Value under double-commitment) might still be
  hidden (not yet known_to this player), rational bots explore for
  certain instead of rolling `explore_bias` — this only overrides the idle
  fallback, not the mismatch/recruit/send priorities above it. A single
  Commander can never hit 2VB (a Planet's two Values are always distinct),
  so this is inert until a player's 2nd Commander is recruited.
- **Invested-surplus-returns-home**: on capture or voluntary withdrawal,
  only the *base* defense value present at moment of capture is lost. Any
  power added afterwards via `strengthen_planet` (tracked via
  `Planet.base_power_at_capture`) returns to the losing/withdrawing
  player's weakest Commander (capped at 10). Rarely exercised in practice
  — bots almost never choose `strengthen_planet` while free Planets exist.
- **Termination**: race-to-15 VB (game ends after the round someone
  crosses it), OR a player's VB drops below 0 → eliminated from taking
  turns (markers stay on board, still capturable). MAX_ROUNDS=60 safety
  cap (~2% of games hit it as of the Commander-recruit feature, N=1500 —
  down from ~4% pre-recruit; anomaly to watch, not a real ending, but no
  longer worsening).
- **Engine bug fixed**: a player's own two Commanders sent to the same
  unclaimed Planet in the same round used to self-cancel (treated as a tie
  between "rivals" who were the same player). Fixed by deduplicating
  arrivals per player before computing the evaluation winner.

## Ruleset versioning (archiving past versions, comparing playability over time)

As of this session, every batch `run_sim_logged.py` logs is auto-tagged
with the git commit it ran under (`sim_log.sqlite.games.git_commit`, plus
a `dirty` flag if the working tree didn't exactly match that commit).
No separate version scheme — git commit hash is the version, the commit
message is its description, `sim_log.sqlite` is the archive. Run
`compare_versions.py` to see win-rate spread (Z2), mean rounds / cap-hit
rate (Z8), and free/contested capture share, one row per version, oldest
first. See `CLAUDE.md`'s "Ruleset versioning" section for the workflow
(commit before logging a batch meant to be comparable later). The
existing `baseline` batch (300 games, pre-dates this feature) was
backfilled to `git_commit='e8c953a'` based on file-mtime/STATUS.md
evidence, not measured live — documented in the backfill commit.

## Z1–Z13 assessment (current)

| # | Principle | Status | Evidence |
|---|---|---|---|
| Z1 | Turn-order fairness | ⚠️ probably OK, thin evidence | Seat win-rate spread ~22–29% on one 1500-trial run with rational bots — looked flat, but not re-verified after the per-Commander scoring fix. Known tie-break artifact: round 2+ ties broken by seat idx (favours low idx), should be randomized. |
| Z2 | No dominant strategy | ❌ **VIOLATED, narrowing further** | Spread keeps narrowing: 25pp (orig.) → 16.6pp (explore-occupy) → 12.4pp (+ Commander recruit) → 10.6pp (+ jackpot-seeking idle policy), N=1500. No single policy is clearly dominant — `lean_stack` 29.5%, `stacker` 28.3%, `lean_explore` 23.3%, `explorer` 18.9% (order between `lean_stack`/`stacker` keeps flipping run to run — within noise, not settled). Still not flat, still the live open problem. |
| Z3 | Every choice matters | not yet tested | No Sobol-index or sensitivity analysis run yet. |
| Z4 | Draws rare | not yet cleanly tested | Early proxy metric (~10% "ties at max VB") was too broad (counted eliminated players); needs a real definition before trusting a number. |
| Z5 | Mutual influence | partial by construction | Competition for shared Planets exists (contested captures observed, e.g. 6/16 in one traced game). "Benefit for others" (Z5c) deliberately left emergent/social (Roman's Diplomacy comparison), not mechanical — confirmed NOT visible to bots in simulation, C-class only. |
| Z6 | Skill wins, not always | untested | No skill-differentiated bot exists yet (all 4 current policies are "equally skilled", differing only in one bias parameter). |
| Z7 | Every game differs | plausible, untested | Random draft + planet shuffle gives per-game variance; not measured directly (e.g. no "does the winning policy change with the specific draw" analysis yet). |
| Z8 | Structural end | ✅ with acknowledged debt | Two structural boundaries (race-to-15, elimination <0) plus a 60-round safety cap (fallback, not the intended ending). Cap-hit rate spiked 4.3%→16.1% after explore-direct-occupation, then dropped to 2.1% after adding the Commander recruit feature (2nd Commander unlocks a 2nd action/round sooner, speeds convergence) — net better than the original baseline. Not being chased deliberately (ending/convergence expected to keep moving as more rules land, per Roman) but currently trending the right way on its own. |
| Z9 | Kingmaking priced, not free | plausible | Ties favour incumbent (raises cost of a weak player flipping a planet zero-risk); eliminated players' markers stay as neutral obstacles, not weapons. Not stress-tested via counterfactual sweep. |
| Z10 | Randomness before decisions | ✅ | No dice; only randomness is draft + planet shuffle + explore targeting, all pre-decision. |
| Z11 | Few rules, real depth | ✅ so far | 6 actions (added `recruit`), 1 combat rule (now also covers guarded Planets), 1 scoring rule. First Planet-feature type (Commander) added, framed as one of a future family. |
| Z12 | No snowball / suspense to the end | ❌ tied to Z2 | Same mechanism as Z2 — Power is free and permanent, so an early lead compounds. First boredom-proxy pass done (`analyze_boredom.py`, 30-game detailed `baseline` sample; see below) — proxies only, not a definition of fun, C-class stays necessary. |
| Z13 | Nothing free | ✅ | Single currency (the Commander-turn); explore/withdraw/strengthen all cost the same scarce action. |

## Z12 boredom-proxy pass (`analyze_boredom.py`)

30-game detailed `baseline` sample from `sim_log.sqlite`, replayed from the
stored seed to reconstruct per-round VB (schema has no per-round VB column;
replay verified byte-for-byte identical to the stored `actions` table on
all 30 games — deterministic, safe to trust). Five proxies, per handoff
step 2; none of these define "fun", all are C-class-pending correlates:

- **Action-distribution entropy per policy per round**: no consistent
  trend. `lean_explore` declines round-over-round (1.83→1.35 bits,
  first-half vs. second-half of its own rounds); `stacker` *rises*
  (1.48→2.01); `explorer`/`lean_stack` roughly flat. N=30 games / ≤10
  rounds each gives thin per-round samples (n as low as 6–15 by round 8+)
  — no usable signal either way yet, not narrow enough to call "repetition
  builds over time" true or false.
- **Lag-1 repeat rate** (P(action_t == action_t-1) per policy, pooled):
  0.43–0.51 across all four policies, all ~0.13–0.19 above what their own
  action-type mix would predict under i.i.d. — real positive
  autocorrelation (bursty play: repeated `explore` while jackpot-seeking,
  repeated `strengthen_home` while patient-building, etc.), but the excess
  is similar magnitude across all four policies, so it doesn't distinguish
  any one policy as more repetitive/boring than the others.
- **zlib compression ratio** of each game's action log: mean 0.319, narrow
  range (0.274–0.371) across all 30 games. Stack-family-won games (0.325)
  vs. explore-family-won games (0.314) — no meaningful split, within noise
  at this N.
- **Suspense profile** (Ely et al. quadratic-variation of belief-in-
  eventual-winner, proxy belief = own positive VB share of the table):
  the one proxy with a real, non-confounded signal. When a stack-family
  policy (`stacker`/`lean_stack`) wins, the >50%-belief threshold is
  reached later (round 2.5 avg, ~30% into that game's own length) and
  less reliably (only 71% of stack-family wins ever cross 50% belief
  before the game ends) than when an explore-family policy wins (round
  1.3, ~17% into the game, 88% cross the threshold). This **supports**
  the standing Z2/Z12 diagnosis directly: explorer-family wins read as an
  early first-mover land-grab that locks in fast; stack-family wins read
  as the "late one-commit sweep" already named in the diagnosis above —
  genuinely undecided until near the end, which is what makes it land as
  disproportionate when it lands. (Raw summed suspense score itself is a
  worse readout than commit-round/commit-fraction here: a single big early
  jump for an explore-family win inflates the sum despite representing an
  *early* decision, the opposite of what "high suspense" should mean —
  noted as a limitation of the plain quadratic-variation number, not of
  the commit-round readout.) N=14 stack-family / 16 explore-family wins —
  real direction, small sample, re-check after the next structural change.
- **Trajectory clustering** (whole-game action bigrams, greedy cosine
  clustering, threshold 0.90): 17 distinct clusters out of 30 games —
  largest cluster n=9 (mixed winner policies), rest singletons/small. No
  single dominant "story" at this coarse resolution; clustering is
  greedy/order-dependent so treat the count as indicative, not a stable
  partition.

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
**Tested, kept**: Commander Planet-feature + `recruit` action (see
Confirmed ruleset) — N=1500, baseline cell, on top of the above: win rate
spread 16.6pp→12.4pp (`lean_stack` 30.9%, `stacker` 25.9%, `lean_explore`
24.7%, `explorer` 18.5%; a N=3000 cross-check via `run_sim_v4_overlap.py`
gives `stacker` 29.4%, `lean_stack` 28.4%, `lean_explore` 25.1%,
`explorer` 17.2% — `stacker`/`lean_stack` order flips between runs, i.e.
within noise, but no policy reads as clearly dominant in either). Also
structural, not calibration. Unlike the explore-occupation change, this
one *improved* Z8 instead of costing it: mean rounds 16.3→9.8 (better
than the pre-explore-occupation 10.6 baseline too), cap-hit 16.1%→2.1%
(better than the original 4.3%). Best guess why: going from 1→2
Commanders mid-game unlocks a 2nd action/round, so the recruit path
speeds up scoring throughput enough to outweigh the earlier slowdown.
**Tested, kept**: jackpot-seeking idle policy (see Confirmed ruleset) —
N=1500, baseline cell, on top of the above: win rate spread 12.4pp→10.6pp
(`lean_stack` 29.5%, `stacker` 28.3%, `lean_explore` 23.3%, `explorer`
18.9%), mean rounds 9.8→9.5, cap-hit 2.1%→1.8%. Small further narrowing,
same direction as the last two changes, but this one is a bot-policy
quality fix, not a rule/mechanism change — flagging so it doesn't get
mis-read alongside the structural ones above it. Underlying behaviour
(sim_log.sqlite, 30-game detailed sample, post-change): `stacker` still
only explores 16% of its actions (close to its own bare `explore_bias` —
the jackpot override rarely ends up mattering for it in practice) vs.
`explorer` at 41%; `stacker`'s average final Commander count ticked up
slightly, 1.42→1.47 (measured pre/post on separate 300-game batches).
Reads as `lean_stack`/`explorer` picking up more of the win-rate slack
than `stacker` actually reforming its behaviour — not a strong effect yet.
**Tested, rejected**: `actions_divisor` (extra actions per owned Planet) —
no effect, slightly counterproductive at low divisors (rewards the
snowball rather than countering it).
**Tested, mostly rejected**: `Config.planet_power_cap` (per-planet Power
cap, TI/Diplomacy style — a Planet's `marker_power` can never exceed X,
regardless of source: capture value or repeated `strengthen_planet`) —
N=1500, baseline cell, `X ∈ {2, 3, 5}`: spread barely moves (10.6pp
baseline → 9.7pp at X=2, 10.0pp at X=3, 10.6pp — no change — at X=5), vs.
`marker_defense_power=1`'s 6.3pp on the same baseline. The cap *is* biting
(83% of games clamp at least one assignment at X=2, down to 24% at X=5)
and contested captures do rise a bit (3541 baseline → 4600 at X=2), but
not enough to touch the win-rate spread — consistent with the standing
diagnosis that defense mechanics are secondary (most captures are of
*free* Planets: 14139/3541 free/contested at baseline, ~80% free). At the
one setting where it does move the spread, `X=1`, the result is not new
information: `planet_power_cap=1` reproduces `marker_defense_power=1`
*exactly* (identical win-rate breakdown and identical free/contested
capture counts, byte-for-byte, same seed) — because at X=1 every capture's
`marker_power` floors to 1 regardless of the capturing Commander's actual
Power, which is precisely what `marker_defense_power=1` already does. The
one real difference between the two levers (`planet_power_cap` also caps
`strengthen_planet`, `marker_defense_power` doesn't touch it) never shows
up because bots almost never use `strengthen_planet` (see Confirmed
ruleset). **Conclusion: this is a calibration finding, not a structural
one** — `planet_power_cap` is not a cheaper/different path to the
diagnosis, it's the same mechanism as the already-tested lever, and only
matches its effect at the calibration point where the two levers become
mechanically identical. Combination sweep (`marker_defense_power=1` ×
`planet_power_cap ∈ {2,3,5}`) confirms this: identical breakdown to
`marker_defense_power=1` alone at every X — no synergy, because mdp=1
already forces every capture's value below all three tested caps, so the
cap never has anything left to clamp (cap-hit rate drops to 0.5–1.3% of
games). Not worth carrying as a separate lever; if a per-planet cap is
wanted going forward, use `marker_defense_power`, not this.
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
- Mismatch-planet frustration (a held Planet matching neither identity
  Value scores −1 — 6/15 Planets for a two-distinct-Value identity, 10/15
  under double commitment or with a single Commander): undecidable between
  a Z3 violation (dead choice, Sobol ≈ 0) and intended Z13/Z5 tension —
  resolve with a Sobol index of the match/mismatch decision, not by
  intuition. **Proposed parametrization (design only, not implemented,
  needs confirmation before coding)**: today there's no real "take
  mismatch vs. ignore" choice to measure — direct-occupation `explore`
  claims an unclaimed Planet before its Values are known, and the current
  policy withdraws a mismatch instantly and unconditionally
  (`_mismatched_own`, top priority in every policy). The decidable
  question is what happens *after* the mismatch is revealed: hold vs.
  withdraw. Two factors: (1) `p_hold_mismatch ∈ [0,1]` — per-round
  probability of holding instead of withdrawing (re-rolled each round the
  mismatch persists; p=0 reproduces exactly today's behaviour, so it's a
  strict superset, not a new mechanic); (2) `denial_weight ∈ [0,1]` — how
  much the hold decision weighs "withdrawing hands this Planet to a rival
  who'd score ≥1 on it" (0 = purely selfish/myopic, 1 = always hold if any
  rival with `known_to` visibility would score positively) — this factor
  is what would let the analysis actually distinguish Z3-dead-choice from
  intended Z5/Z13 denial tension, since a Sobol index near 0 on
  `p_hold_mismatch` alone wouldn't rule out denial-driven holding
  mattering. Outputs to regress: win rate of the exhibiting policy, and a
  "rounds spent VB-negative from held mismatches" regret metric. Per
  `zasady_hry_v0.md` §7's own method (parameter sweep before anything
  heavier), start with a plain OFAT sweep of `p_hold_mismatch` alone
  (denial_weight=0) before adding the second factor and any real
  Sobol/Saltelli machinery — stdlib-only per this repo's constraint, so a
  proper Sobol sampler would need to be hand-rolled, not pulled from
  SALib.
- Phase 0 candidates parked (paper evaluation per `zasady_hry_v0.md` §7
  before any code): (a) VB → Motivace as scoring currency; (b) Commander
  required per Planet, possibly replacing Planet Values. Both invalidate
  all existing simulation data.
- Winner selection at race_to_target breaks a VB tie by seat index
  (`max()` returns the first) — same artifact class as the round 2+
  turn-order tie-break above; matters for any future Z4 draw metric.
- `sim_log.sqlite`'s `baseline` run_tag mixes games from more than one
  ruleset version under one label (30 detailed games logged post-jackpot-
  policy, an earlier 1.42-avg-Commanders comparison batch never
  committed) — `git_commit`/`compare_versions.py` (see below) now
  separates versions within a shared run_tag going forward, but doesn't
  retroactively fix batches that predate the jackpot-policy change and
  were never logged to begin with.
