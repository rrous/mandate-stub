# CLAUDE.md — Mandate STUB v0

This repo is a minimal, throwaway simulation prototype of ONE sub-system of a
larger board game (Mandate — full design in a separate project, not here).
The goal is to test rule ideas against the design principles in
`zasady_hry_v0.md` (Z1–Z13) before they get built as a physical
prototype. Not the full game — just the stub.

## Read first, every session
1. `STATUS.md` — current confirmed ruleset, open problems, what's already
   been tried and rejected/confirmed. This is the living source of truth,
   not this file. Update it whenever a rule changes.
2. `zasady_hry_v0.md` — the Z1–Z13 principles everything gets judged
   against. `mandate_design_v1.md` — parent game context, only needed
   if a stub rule needs to trace back to the full design's intent.

## How Roman works, and what he expects back
- Design decisions happen conversationally, one at a time. Implement
  exactly what was agreed, don't extrapolate ahead of it.
- Prefer small, targeted edits (`str_replace`-equivalent) over rewriting
  files, once a rule is stable — this repo has already been rewritten from
  scratch several times before it existed as a repo, and Roman explicitly
  wants that to stop.
- No degenerate test bots (pure-random, do-nothing). All policies in
  `policies_rational.py` must represent plausible rational play.
- When reporting simulation results: be objective, no praise, no hedging.
  State plainly when a change makes something worse — this has already
  happened once (see STATUS.md, actions-per-planet lever).
- Explicitly distinguish a **structural** fix (changes the mechanism) from
  a **calibration** fix (tunes a number without changing the mechanism) —
  this distinction is the core diagnostic method in
  `zasady_hry_v0.md` §7 and matters a lot to Roman.
- After any rule/engine change: re-run the relevant script(s) below and
  report deltas, don't just describe the change.

## Running things
```
python3 trace.py                 # one seeded game, per-round summary table
python3 trace_detailed.py        # one seeded game, full per-action + board log (verbose)
python3 run_sim_v3.py            # Monte Carlo sweep: baseline vs. marker_defense_power vs. actions_divisor vs. planet_power_cap
python3 run_sim_v4_overlap.py    # Monte Carlo: does win rate correlate with identity Value-overlap?
python3 run_sim_logged.py --run-tag <label> -n 1500   # persist a batch to sim_log.sqlite (see below)
python3 analyze_boredom.py       # Z12 boredom proxies (entropy, autocorr, compression, suspense,
                                  # trajectory clustering) on a run_tag's detailed games, via seed replay
```
For a new hypothesis Roman raises ("does X correlate with the win rate"),
copy the pattern in `run_sim_v4_overlap.py` rather than writing a new
harness from scratch — it already handles trial looping, seat-permutation,
and per-trial data capture correctly.

## Persistent simulation log (`sim_log.sqlite`)
`run_sim_logged.py` persists games to `sim_log.sqlite` (schema in
`simlog.py`) instead of just printing a summary — one row per game/seat
always, plus full per-action/per-capture detail for a bounded `--detailed-n`
subset. Query it directly (`python3 -m sqlite3` isn't installed here — use
Python's `sqlite3` module) for retrospective analytical questions instead
of writing a new one-off harness for every question. The file is committed
(this environment doesn't persist otherwise) — expect it to grow; re-run
`run_sim_logged.py` with a `--run-tag` per lever/hypothesis so queries can
`GROUP BY run_tag`.

## After every session
Update `STATUS.md`: move resolved open questions into the confirmed
ruleset section, add new open questions, and record any new sim results
(win-rate tables, not just prose conclusions).
