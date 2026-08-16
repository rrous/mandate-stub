# Mandate — STUB v0

Minimal simulation prototype for one sub-system of *Mandate* (space political
allegory board game). Tests rule ideas against the design principles in
`zasady_hry_v0.md` before anything gets built as a physical prototype.

For Claude Code sessions: start with `CLAUDE.md`, then `STATUS.md`.

## Quick start
```bash
python3 trace.py                 # one seeded game, per-round table
python3 trace_detailed.py        # one seeded game, full per-action log
python3 run_sim_v3.py            # Monte Carlo lever sweep
python3 run_sim_v4_overlap.py    # Monte Carlo: win-rate vs. identity overlap
python3 run_sim_logged.py --run-tag <label> -n 1500   # persist a batch to sim_log.sqlite
python3 analyze_boredom.py       # Z12 boredom proxies from a sim_log.sqlite run_tag (seed replay)
python3 compare_versions.py      # objective playability metrics across ruleset versions (git commits)
```
No dependencies beyond the Python 3 standard library.

## Layout
```
entities.py             Value/Commander/Planet/Player, generation, scoring
engine.py                Game loop, combat resolution, turn order
policies_rational.py     Rational bot family (explorer..stacker spectrum)
trace.py, trace_detailed.py, run_sim_v3.py, run_sim_v4_overlap.py,
  analyze_boredom.py, compare_versions.py     analysis scripts
simlog.py, run_sim_logged.py, sim_log.sqlite   persistent simulation log (SQLite),
  versioned by git commit -- see compare_versions.py
zasady_hry_v0.md         design principles (Z1-Z13) everything is judged against
mandate_design_v1.md     parent game context
STATUS.md                current ruleset + Z1-Z13 assessment (living doc)
handoff_2026-08-12.md    chat-session handoff (workflow decision: sim analyses live here, not in chat)
```
