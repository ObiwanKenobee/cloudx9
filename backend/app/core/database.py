import duckdb
from pathlib import Path
from app.core.config import settings

_conn: duckdb.DuckDBPyConnection | None = None


def get_db() -> duckdb.DuckDBPyConnection:
    global _conn
    if _conn is None:
        Path(settings.database_path).parent.mkdir(parents=True, exist_ok=True)
        _conn = duckdb.connect(settings.database_path)
        _init_schema(_conn)
    return _conn


def _init_schema(conn: duckdb.DuckDBPyConnection) -> None:
    conn.executemany("", [])  # no-op to ensure connection is live
    conn.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            team_id     VARCHAR PRIMARY KEY,
            name        VARCHAR NOT NULL,
            short_name  VARCHAR,
            region      VARCHAR,
            created_at  TIMESTAMP DEFAULT current_timestamp
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS players (
            player_id   VARCHAR PRIMARY KEY,
            team_id     VARCHAR REFERENCES teams(team_id),
            ign         VARCHAR NOT NULL,
            real_name   VARCHAR,
            role        VARCHAR,
            region      VARCHAR
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS matches (
            match_id        VARCHAR PRIMARY KEY,
            tournament      VARCHAR,
            stage           VARCHAR,
            team_a_id       VARCHAR REFERENCES teams(team_id),
            team_b_id       VARCHAR REFERENCES teams(team_id),
            winner_id       VARCHAR,
            match_date      TIMESTAMP,
            patch           VARCHAR,
            best_of         INTEGER
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS maps (
            map_id      VARCHAR PRIMARY KEY,
            match_id    VARCHAR REFERENCES matches(match_id),
            map_name    VARCHAR NOT NULL,
            map_number  INTEGER,
            team_a_score INTEGER,
            team_b_score INTEGER,
            winner_id   VARCHAR
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS rounds (
            round_id        VARCHAR PRIMARY KEY,
            map_id          VARCHAR REFERENCES maps(map_id),
            round_number    INTEGER NOT NULL,
            winning_team_id VARCHAR,
            win_condition   VARCHAR,
            spike_planted   BOOLEAN DEFAULT FALSE,
            spike_defused   BOOLEAN DEFAULT FALSE,
            economy_type    VARCHAR,
            duration_ms     INTEGER
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS player_round_stats (
            id              VARCHAR PRIMARY KEY,
            round_id        VARCHAR REFERENCES rounds(round_id),
            player_id       VARCHAR REFERENCES players(player_id),
            team_id         VARCHAR REFERENCES teams(team_id),
            agent           VARCHAR,
            kills           INTEGER DEFAULT 0,
            deaths          INTEGER DEFAULT 0,
            assists         INTEGER DEFAULT 0,
            first_kill      BOOLEAN DEFAULT FALSE,
            first_death     BOOLEAN DEFAULT FALSE,
            loadout_value   INTEGER,
            remaining_creds INTEGER,
            weapon_primary  VARCHAR,
            armor           VARCHAR
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS ability_events (
            event_id    VARCHAR PRIMARY KEY,
            round_id    VARCHAR REFERENCES rounds(round_id),
            player_id   VARCHAR REFERENCES players(player_id),
            agent       VARCHAR,
            ability     VARCHAR,
            event_time_ms INTEGER
        )
    """)
