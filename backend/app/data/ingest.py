"""
GRID Esports Data Ingestion Pipeline

Parses GRID match JSON files and normalizes them into the ORACLE schema.
Only maps fields that are confirmed present in the GRID dataset structure.
"""
import json
import uuid
import logging
from pathlib import Path
from typing import Any

import duckdb

from app.core.database import get_db
from app.models.schemas import IngestionResult

logger = logging.getLogger(__name__)


def ingest_directory(source_dir: str) -> IngestionResult:
    """Ingest all JSON files from a directory."""
    path = Path(source_dir)
    if not path.exists():
        return IngestionResult(files_processed=0, matches_loaded=0, rounds_loaded=0,
                               errors=[f"Directory not found: {source_dir}"])

    files = list(path.glob("**/*.json"))
    errors: list[str] = []
    matches_loaded = 0
    rounds_loaded = 0

    for f in files:
        try:
            result = ingest_file(str(f))
            matches_loaded += result.matches_loaded
            rounds_loaded += result.rounds_loaded
            errors.extend(result.errors)
        except Exception as e:
            errors.append(f"{f.name}: {e}")

    return IngestionResult(
        files_processed=len(files),
        matches_loaded=matches_loaded,
        rounds_loaded=rounds_loaded,
        errors=errors,
    )


def ingest_file(filepath: str) -> IngestionResult:
    """Ingest a single GRID JSON match file."""
    with open(filepath) as f:
        data = json.load(f)

    conn = get_db()

    # GRID data may be a single match object or a list
    if isinstance(data, list):
        results = [_ingest_match(conn, m) for m in data]
        return IngestionResult(
            files_processed=1,
            matches_loaded=sum(r.matches_loaded for r in results),
            rounds_loaded=sum(r.rounds_loaded for r in results),
            errors=[e for r in results for e in r.errors],
        )
    return _ingest_match(conn, data)


def _ingest_match(conn: duckdb.DuckDBPyConnection, data: dict[str, Any]) -> IngestionResult:
    errors: list[str] = []
    rounds_loaded = 0

    try:
        match_id = str(data.get("id") or data.get("matchId") or uuid.uuid4())
        tournament = data.get("tournament", {})
        tournament_name = tournament.get("name", "") if isinstance(tournament, dict) else str(tournament)

        teams_data = data.get("teams", [])
        team_ids: list[str] = []

        for team in teams_data:
            tid = str(team.get("id") or uuid.uuid4())
            team_ids.append(tid)
            conn.execute("""
                INSERT OR IGNORE INTO teams (team_id, name, short_name, region)
                VALUES (?, ?, ?, ?)
            """, [tid, team.get("name", "Unknown"), team.get("shortName"), team.get("region")])

            for player in team.get("players", []):
                pid = str(player.get("id") or uuid.uuid4())
                conn.execute("""
                    INSERT OR IGNORE INTO players (player_id, team_id, ign, real_name, role)
                    VALUES (?, ?, ?, ?, ?)
                """, [pid, tid, player.get("ign") or player.get("name", "Unknown"),
                      player.get("realName"), player.get("role")])

        team_a_id = team_ids[0] if len(team_ids) > 0 else None
        team_b_id = team_ids[1] if len(team_ids) > 1 else None
        winner_id = _resolve_winner(data, team_ids)

        conn.execute("""
            INSERT OR IGNORE INTO matches
                (match_id, tournament, stage, team_a_id, team_b_id, winner_id, match_date, patch, best_of)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [match_id, tournament_name, data.get("stage"),
              team_a_id, team_b_id, winner_id,
              data.get("date") or data.get("startedAt"),
              data.get("patch"), data.get("bestOf")])

        for map_data in data.get("maps", []):
            rounds_loaded += _ingest_map(conn, match_id, map_data, errors)

    except Exception as e:
        errors.append(str(e))
        return IngestionResult(files_processed=0, matches_loaded=0, rounds_loaded=0, errors=errors)

    return IngestionResult(files_processed=0, matches_loaded=1, rounds_loaded=rounds_loaded, errors=errors)


def _ingest_map(conn: duckdb.DuckDBPyConnection, match_id: str,
                map_data: dict[str, Any], errors: list[str]) -> int:
    map_id = str(map_data.get("id") or uuid.uuid4())
    scores = map_data.get("scores", {})
    teams = map_data.get("teams", [])
    score_a = scores.get("teamA") if isinstance(scores, dict) else (teams[0].get("score") if teams else None)
    score_b = scores.get("teamB") if isinstance(scores, dict) else (teams[1].get("score") if len(teams) > 1 else None)

    conn.execute("""
        INSERT OR IGNORE INTO maps (map_id, match_id, map_name, map_number, team_a_score, team_b_score, winner_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, [map_id, match_id, map_data.get("name") or map_data.get("mapName", "Unknown"),
          map_data.get("number") or map_data.get("mapNumber"),
          score_a, score_b, map_data.get("winnerId")])

    rounds_loaded = 0
    for round_data in map_data.get("rounds", []):
        try:
            _ingest_round(conn, map_id, round_data)
            rounds_loaded += 1
        except Exception as e:
            errors.append(f"Round ingestion error: {e}")

    return rounds_loaded


def _ingest_round(conn: duckdb.DuckDBPyConnection, map_id: str, round_data: dict[str, Any]) -> None:
    round_id = str(round_data.get("id") or uuid.uuid4())
    conn.execute("""
        INSERT OR IGNORE INTO rounds
            (round_id, map_id, round_number, winning_team_id, win_condition,
             spike_planted, spike_defused, economy_type, duration_ms)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, [round_id, map_id,
          round_data.get("number") or round_data.get("roundNumber", 0),
          round_data.get("winningTeamId") or round_data.get("winnerId"),
          round_data.get("winCondition") or round_data.get("outcome"),
          bool(round_data.get("spikePlanted", False)),
          bool(round_data.get("spikeDefused", False)),
          round_data.get("economyType") or round_data.get("buyType"),
          round_data.get("durationMs") or round_data.get("duration")])

    for player_stat in round_data.get("playerStats", []):
        _ingest_player_round_stat(conn, round_id, player_stat)

    for ability_event in round_data.get("abilityEvents", []):
        _ingest_ability_event(conn, round_id, ability_event)


def _ingest_player_round_stat(conn: duckdb.DuckDBPyConnection,
                               round_id: str, stat: dict[str, Any]) -> None:
    stat_id = str(stat.get("id") or uuid.uuid4())
    loadout = stat.get("loadout") or stat.get("equipment") or {}
    conn.execute("""
        INSERT OR IGNORE INTO player_round_stats
            (id, round_id, player_id, team_id, agent, kills, deaths, assists,
             first_kill, first_death, loadout_value, remaining_creds, weapon_primary, armor)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, [stat_id, round_id,
          str(stat.get("playerId") or stat.get("player", {}).get("id", "")),
          str(stat.get("teamId") or ""),
          stat.get("agent") or stat.get("agentName"),
          int(stat.get("kills", 0)),
          int(stat.get("deaths", 0)),
          int(stat.get("assists", 0)),
          bool(stat.get("firstKill", False)),
          bool(stat.get("firstDeath", False)),
          int(loadout.get("value", 0)) if isinstance(loadout, dict) else 0,
          int(stat.get("remainingCredits", stat.get("remainingCreds", 0))),
          loadout.get("primaryWeapon") or loadout.get("weapon") if isinstance(loadout, dict) else None,
          loadout.get("armor") if isinstance(loadout, dict) else None])


def _ingest_ability_event(conn: duckdb.DuckDBPyConnection,
                           round_id: str, event: dict[str, Any]) -> None:
    event_id = str(event.get("id") or uuid.uuid4())
    conn.execute("""
        INSERT OR IGNORE INTO ability_events
            (event_id, round_id, player_id, agent, ability, event_time_ms)
        VALUES (?, ?, ?, ?, ?, ?)
    """, [event_id, round_id,
          str(event.get("playerId") or ""),
          event.get("agent") or event.get("agentName"),
          event.get("ability") or event.get("abilityName"),
          event.get("timeMs") or event.get("time")])


def _resolve_winner(data: dict[str, Any], team_ids: list[str]) -> str | None:
    if winner := data.get("winnerId") or data.get("winner"):
        return str(winner)
    # Some GRID formats encode winner as team index
    winner_idx = data.get("winnerIndex")
    if winner_idx is not None and len(team_ids) > winner_idx:
        return team_ids[winner_idx]
    return None
