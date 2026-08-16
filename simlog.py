"""
Mandate STUB v0 -- simulation log. Persists games to a local SQLite file so
later analytical questions ("does X correlate with the win rate", "how often
does recruit fire before round 5") don't each need a bespoke harness written
from scratch.

Two tiers, matched to run_sim_logged.py's --detailed-n:
  - Always: one row in `games` (config, winner, end_reason, rounds_played,
    capture-count aggregates) and one row per seat in `game_players` (policy,
    final_vb, alive, commander count). Cheap -- fine at N=thousands.
  - Opt-in per game (`detailed=1`): every single action in `actions`, and every
    successful capture/recruit event in `captures`. An order of magnitude more
    rows than the summary tier, so run_sim_logged.py only turns it on for a
    bounded --detailed-n games per batch, not the whole run.

`run_tag` groups games from one run_sim_logged.py invocation (one lever
setting / one hypothesis) so queries can GROUP BY / compare across tags.
"""
import os
import sqlite3
import subprocess

SCHEMA = """
CREATE TABLE IF NOT EXISTS games (
    game_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_tag TEXT NOT NULL,
    seed INTEGER NOT NULL,
    marker_defense_power INTEGER,
    actions_divisor INTEGER,
    planet_power_cap INTEGER,
    winner_seat INTEGER,
    winner_policy TEXT,
    end_reason TEXT NOT NULL,
    rounds_played INTEGER NOT NULL,
    n_captures_free INTEGER NOT NULL,
    n_captures_contested INTEGER NOT NULL,
    n_recruits INTEGER NOT NULL,
    n_guardians_defeated INTEGER NOT NULL,
    detailed INTEGER NOT NULL DEFAULT 0,
    git_commit TEXT,   -- short hash of the ruleset version this game ran under (see
                        -- get_git_state / compare_versions.py); NULL for games logged
                        -- before this column existed
    dirty INTEGER       -- 1 if the working tree had uncommitted changes (outside this
                         -- db file itself) at record time -- git_commit alone can't
                         -- reproduce a dirty run
);
CREATE TABLE IF NOT EXISTS game_players (
    game_id INTEGER NOT NULL REFERENCES games(game_id),
    seat INTEGER NOT NULL,
    policy TEXT NOT NULL,
    final_vb INTEGER NOT NULL,
    alive INTEGER NOT NULL,
    n_commanders INTEGER NOT NULL,
    is_winner INTEGER NOT NULL,
    PRIMARY KEY (game_id, seat)
);
CREATE TABLE IF NOT EXISTS actions (
    game_id INTEGER NOT NULL REFERENCES games(game_id),
    round INTEGER NOT NULL,
    seat INTEGER NOT NULL,
    policy TEXT NOT NULL,
    commander_power INTEGER,
    action TEXT NOT NULL,
    target_planet INTEGER
);
CREATE TABLE IF NOT EXISTS captures (
    game_id INTEGER NOT NULL REFERENCES games(game_id),
    round INTEGER NOT NULL,
    planet INTEGER NOT NULL,
    new_owner_seat INTEGER NOT NULL,
    new_owner_policy TEXT NOT NULL,
    old_owner_seat INTEGER,
    old_owner_policy TEXT,
    contested INTEGER NOT NULL,
    power_used INTEGER NOT NULL,
    recruited INTEGER NOT NULL,
    defeated_guardian INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_games_run_tag ON games(run_tag);
CREATE INDEX IF NOT EXISTS idx_game_players_policy ON game_players(policy);
CREATE INDEX IF NOT EXISTS idx_actions_game ON actions(game_id);
CREATE INDEX IF NOT EXISTS idx_captures_game ON captures(game_id);
"""


def get_conn(path):
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    _migrate(conn)
    return conn


def _migrate(conn):
    """Adds columns introduced after games already existed in a committed
    sim_log.sqlite (CREATE TABLE IF NOT EXISTS doesn't retrofit existing
    tables). Safe to call on every connect -- no-ops once columns exist."""
    cols = {row[1] for row in conn.execute("PRAGMA table_info(games)")}
    for name, decl in [("planet_power_cap", "INTEGER"), ("git_commit", "TEXT"),
                        ("dirty", "INTEGER")]:
        if name not in cols:
            conn.execute(f"ALTER TABLE games ADD COLUMN {name} {decl}")


def get_git_state(repo_dir=None):
    """Best-effort (short_commit, dirty) of the working tree, so every logged
    batch can be tied back to the exact ruleset version it ran under --
    see compare_versions.py. dirty=True means tracked files OTHER than the
    sim_log.sqlite db itself (which this run is about to modify, so it's
    excluded from the check) differ from that commit -- i.e. git_commit
    alone won't fully reproduce this batch. Returns (None, None) if git is
    unavailable (e.g. not a checkout) -- pre-versioning rows in this repo's
    committed db are also NULL for this reason, not because they're a
    different case."""
    repo_dir = repo_dir or os.path.dirname(os.path.abspath(__file__))
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=repo_dir,
            capture_output=True, text=True, check=True).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain", "--", ".", ":!sim_log.sqlite"],
            cwd=repo_dir, capture_output=True, text=True, check=True).stdout
        return commit, bool(status.strip())
    except Exception:
        return None, None


def record_game(conn, run_tag, seed, config, game, seat_policy, detailed,
                 git_commit=None, dirty=None):
    """seat_policy: dict seat_idx -> policy name string. game must have been run
    with record_captures=True (record_actions=True too, iff detailed).
    git_commit/dirty: pass the result of get_git_state(), called once per batch
    (not per game) by the caller -- see run_sim_logged.py."""
    free = sum(1 for e in game.capture_log if not e["contested"])
    contested = sum(1 for e in game.capture_log if e["contested"])
    recruits = sum(1 for e in game.capture_log if e.get("recruited"))
    guardians_defeated = sum(1 for e in game.capture_log if e.get("defeated_guardian"))

    cur = conn.execute(
        "INSERT INTO games (run_tag, seed, marker_defense_power, actions_divisor, "
        "planet_power_cap, winner_seat, winner_policy, end_reason, rounds_played, "
        "n_captures_free, n_captures_contested, n_recruits, n_guardians_defeated, "
        "detailed, git_commit, dirty) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (run_tag, seed, config.marker_defense_power, config.actions_divisor,
         config.planet_power_cap, game.winner, seat_policy.get(game.winner),
         game.end_reason, game.rounds_played, free, contested, recruits,
         guardians_defeated, int(detailed), git_commit,
         None if dirty is None else int(dirty)),
    )
    game_id = cur.lastrowid

    for p in game.players:
        conn.execute(
            "INSERT INTO game_players (game_id, seat, policy, final_vb, alive, "
            "n_commanders, is_winner) VALUES (?,?,?,?,?,?,?)",
            (game_id, p.idx, seat_policy[p.idx], p.vb, int(p.alive),
             len(p.commanders), int(p.idx == game.winner)),
        )

    if detailed:
        for e in game.action_log:
            conn.execute(
                "INSERT INTO actions (game_id, round, seat, policy, commander_power, "
                "action, target_planet) VALUES (?,?,?,?,?,?,?)",
                (game_id, e["round"], e["player"], seat_policy[e["player"]],
                 e["commander_power"], e["action"], e["target"]),
            )
        for e in game.capture_log:
            old_owner = e["old_owner"]
            conn.execute(
                "INSERT INTO captures (game_id, round, planet, new_owner_seat, "
                "new_owner_policy, old_owner_seat, old_owner_policy, contested, "
                "power_used, recruited, defeated_guardian) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (game_id, e["round"], e["planet"], e["new_owner"], seat_policy[e["new_owner"]],
                 old_owner, seat_policy[old_owner] if old_owner is not None else None,
                 int(e["contested"]), e["power_used"], int(e.get("recruited", False)),
                 int(e.get("defeated_guardian", False))),
            )
    return game_id
