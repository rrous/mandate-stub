# Mandate — STUB v0

Minimal simulation prototype for one sub-system of *Mandate* (space political
allegory board game). Tests rule ideas against the design principles in
`docs/zasady_hry_v0.md` before anything gets built as a physical prototype.

For Claude Code sessions: start with `CLAUDE.md`, then `STATUS.md`.

## Quick start
```bash
python3 trace.py                 # one seeded game, per-round table
python3 trace_detailed.py        # one seeded game, full per-action log
python3 run_sim_v3.py            # Monte Carlo lever sweep
python3 run_sim_v4_overlap.py    # Monte Carlo: win-rate vs. identity overlap
```
No dependencies beyond the Python 3 standard library.

## Layout
```
entities.py             Value/Commander/Planet/Player, generation, scoring
engine.py                Game loop, combat resolution, turn order
policies_rational.py     Rational bot family (explorer..stacker spectrum)
trace.py, trace_detailed.py, run_sim_v3.py, run_sim_v4_overlap.py   analysis scripts
zasady_hry_v0.md         design principles (Z1-Z13) everything is judged against
mandate_design_v1.md     parent game context
STATUS.md                current ruleset + Z1-Z13 assessment (living doc)
```
