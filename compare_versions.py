"""
Mandate STUB v0 -- objective playability comparison across ruleset versions.

The versioning system is deliberately minimal: git commit hash IS the
version identifier, and the commit message IS its description -- nothing
extra to maintain in parallel and no risk of it drifting out of sync with
the code. run_sim_logged.py auto-tags every batch it logs with the commit
it ran under (see simlog.get_git_state); this script groups sim_log.sqlite
by that column and prints the same "objective playability" metrics used
throughout STATUS.md's Z2/Z8/Z12 diagnosis, one row per version, oldest
first -- so a regression or improvement across a rule change is visible in
one table instead of only living in STATUS.md prose (which still gets the
narrative "why", this gives the numbers to check it against).

Only compares games with the same run_tag by default (run_tag='baseline'
-- the lever-off cell) so versions are compared apples-to-apples; a lever
sweep (mdp1, cap2, ...) is a different axis, not a version, and mixing
them into one row would confound the two. Pass --run-tag to look at a
specific lever's history instead, or --all-tags to see every tag's version
history in one run.

Usage:
  python3 compare_versions.py                     # run_tag='baseline' across all versions
  python3 compare_versions.py --run-tag mdp1       # one lever's tag across all versions
  python3 compare_versions.py --all-tags           # every run_tag separately
"""
import argparse
import sqlite3
import subprocess
from collections import defaultdict

DB_PATH = "sim_log.sqlite"
POLICY_ORDER = ["explorer", "lean_explore", "lean_stack", "stacker"]


def commit_subject(commit):
    if commit is None:
        return "(unversioned -- logged before git_commit tracking existed)"
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%s", commit],
                              capture_output=True, text=True, check=True).stdout.strip()
        return out or "(commit not found locally)"
    except Exception:
        return "(commit not found locally)"


def commit_order_key(commit):
    """Sorts by commit date when available so the table reads oldest-first;
    the unversioned (NULL) group sorts before everything, since it predates
    version tracking by construction."""
    if commit is None:
        return "0000-00-00"
    try:
        return subprocess.run(["git", "log", "-1", "--format=%cI", commit],
                               capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return "9999-99-99"  # unresolvable hash -- push to the end, not lost


def print_table(conn, run_tag):
    rows = conn.execute(
        "SELECT game_id, git_commit, dirty, end_reason, rounds_played, "
        "n_captures_free, n_captures_contested FROM games WHERE run_tag=?",
        (run_tag,)
    ).fetchall()
    if not rows:
        print(f"  (no games logged for run_tag={run_tag!r})")
        return

    by_commit = defaultdict(list)
    for game_id, git_commit, dirty, end_reason, rounds_played, free, contested in rows:
        by_commit[git_commit].append((dirty, end_reason, rounds_played, free, contested))

    win_rows = conn.execute(
        "SELECT g.git_commit, gp.policy, COUNT(*), SUM(gp.is_winner) "
        "FROM game_players gp JOIN games g USING(game_id) WHERE g.run_tag=? "
        "GROUP BY g.git_commit, gp.policy", (run_tag,)
    ).fetchall()
    win_by_commit = defaultdict(dict)
    for git_commit, policy, n, wins in win_rows:
        win_by_commit[git_commit][policy] = (wins or 0, n)

    commits = sorted(by_commit, key=commit_order_key)
    for commit in commits:
        entries = by_commit[commit]
        n = len(entries)
        any_dirty = any(d for d, *_ in entries)
        mean_rounds = sum(r for _, _, r, _, _ in entries) / n
        cap_hits = sum(1 for _, er, _, _, _ in entries if er == "max_rounds_cap")
        free_total = sum(f for *_, f, _ in entries)
        contested_total = sum(c for *_, _, c in entries)
        capture_total = free_total + contested_total
        pct_contested = 100 * contested_total / capture_total if capture_total else 0.0

        label = commit if commit is not None else "(none)"
        dirty_flag = " [+dirty]" if any_dirty else ""
        print(f"\n  {label}{dirty_flag}  -- {commit_subject(commit)}")
        print(f"    n={n} games   mean_rounds={mean_rounds:.1f}   "
              f"max_rounds_cap_hit={100*cap_hits/n:.1f}%   "
              f"captures free/contested={free_total}/{contested_total} "
              f"({pct_contested:.0f}% contested)")

        wins = win_by_commit.get(commit, {})
        pct_by_policy = {p: (100 * w / t if t else 0.0) for p, (w, t) in wins.items()}
        spread = (max(pct_by_policy.values()) - min(pct_by_policy.values())
                  if pct_by_policy else None)
        breakdown = "  ".join(f"{p}={pct_by_policy.get(p, 0.0):.1f}%" for p in POLICY_ORDER
                               if p in pct_by_policy)
        spread_str = f"{spread:.1f}pp" if spread is not None else "n/a"
        print(f"    win-rate: {breakdown}   spread={spread_str}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-tag", default="baseline")
    ap.add_argument("--all-tags", action="store_true",
                     help="show every run_tag's version history, not just --run-tag")
    ap.add_argument("--db", default=DB_PATH)
    args = ap.parse_args()

    conn = sqlite3.connect(args.db)
    if args.all_tags:
        tags = [r[0] for r in conn.execute("SELECT DISTINCT run_tag FROM games ORDER BY run_tag")]
    else:
        tags = [args.run_tag]

    for tag in tags:
        print(f"=== run_tag={tag!r} ===")
        print_table(conn, tag)
        print()
    print("Note: rows with very different N, or logged with different --seed values, "
          "aren't a clean read on a rule change -- sampling noise at N<1500 can move the "
          "win-rate spread several points on its own. Use a consistent N (1500, matching "
          "run_sim_v3.py) and the default --seed for batches meant to be compared here.")
    conn.close()


if __name__ == "__main__":
    main()
