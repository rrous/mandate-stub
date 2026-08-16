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
python3 compare_versions.py      # objective playability metrics across ruleset versions (git commits)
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

## Ruleset versioning & comparing playability across versions
Future rules will keep changing a lot as specific game elements get
designed — this repo needs to compare objective playability metrics
against *past* rulesets, not just describe the current one. The
versioning system is deliberately minimal, no separate scheme to
maintain: **a git commit hash IS the ruleset version, the commit message
IS its description.** `run_sim_logged.py` auto-tags every batch it logs
with the commit it ran under (`simlog.get_git_state()`), flagging it
`dirty` if the working tree didn't match that commit exactly. Because of
this:
- **Commit before logging a batch you want comparable later.** A batch
  logged against a dirty tree still gets recorded (with a `dirty` flag
  and a printed warning), but its exact ruleset isn't reproducible from
  the commit hash alone — fine for a quick look, not for the permanent
  record.
- **After confirming a rule change, log a fresh `baseline` batch** (same
  `--run-tag baseline`, no levers) so `compare_versions.py` has a new row
  to show. `run_tag` still separates *levers* (`mdp1`, `cap2`, ...) from
  each other; git commit separates *versions* from each other — they're
  orthogonal axes, don't conflate them.
- **`compare_versions.py`** prints win-rate spread (Z2 proxy), mean
  rounds + MAX_ROUNDS cap-hit rate (Z8 proxy), and free/contested capture
  share, one row per version, oldest first, labelled with the commit's own
  message. Use it instead of relying on STATUS.md prose to remember what
  a past version's numbers were.
- Nothing needs archiving separately — git already keeps every past
  version of the code; `sim_log.sqlite`'s `git_commit` column is what ties
  simulation results back to it.

## After every session
Update `STATUS.md`: move resolved open questions into the confirmed
ruleset section, add new open questions, and record any new sim results
(win-rate tables, not just prose conclusions).
