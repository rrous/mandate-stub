"""
Mandate STUB v0 -- run N games and persist them to sim_log.sqlite (see
simlog.py for schema) instead of just printing a summary. Every game gets a
summary row + capture-count aggregates; the first --detailed-n games of the
batch also get full per-action/per-capture rows.

Point analytical questions at the resulting file with sqlite3 / pandas, e.g.:
  sqlite3 sim_log.sqlite "
    SELECT policy, COUNT(*) games, SUM(is_winner) wins,
           ROUND(100.0*SUM(is_winner)/COUNT(*), 1) win_pct
    FROM game_players GROUP BY policy;"

Usage:
  python3 run_sim_logged.py --run-tag baseline -n 1500
  python3 run_sim_logged.py --run-tag mdp1 -n 1500 --marker-defense-power 1
  python3 run_sim_logged.py --run-tag baseline -n 200 --detailed-n 50
"""
import argparse
import random

from policies_rational import POLICIES, generic_policy
from engine import run_game, Config
from simlog import get_conn, record_game

POLICY_NAMES = list(POLICIES.keys())
DB_PATH = "sim_log.sqlite"


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-tag", required=True,
                     help="label for this batch, e.g. 'baseline', 'mdp1' -- groups games for querying")
    ap.add_argument("-n", type=int, default=1500, help="number of games")
    ap.add_argument("--seed", type=int, default=1, help="master seed (per-game seeds derive from it)")
    ap.add_argument("--marker-defense-power", type=int, default=None)
    ap.add_argument("--actions-divisor", type=int, default=None)
    ap.add_argument("--detailed-n", type=int, default=20,
                     help="first N games of this batch also get full per-action/capture detail")
    ap.add_argument("--db", default=DB_PATH)
    args = ap.parse_args()

    config = Config(marker_defense_power=args.marker_defense_power,
                     actions_divisor=args.actions_divisor)
    conn = get_conn(args.db)
    master_rng = random.Random(args.seed)

    for i in range(args.n):
        game_seed = master_rng.randrange(1 << 30)
        rng = random.Random(game_seed)
        perm = POLICY_NAMES[:]
        rng.shuffle(perm)
        policies_by_idx = {j: POLICIES[perm[j]] for j in range(4)}
        seat_policy = {j: perm[j] for j in range(4)}
        detailed = i < args.detailed_n

        game = run_game(rng, policies_by_idx, config=config, generic_policy=generic_policy,
                         record_captures=True, record_actions=detailed)
        record_game(conn, args.run_tag, game_seed, config, game, seat_policy, detailed)

    conn.commit()
    conn.close()
    n_detailed = min(args.detailed_n, args.n)
    print(f"Logged {args.n} games (run_tag={args.run_tag!r}, {n_detailed} with full "
          f"per-action detail) to {args.db}")


if __name__ == "__main__":
    main()
