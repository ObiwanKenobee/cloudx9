"""
ORACLE Backend Tests

Tests cover: data ingestion, profiling analytics, foresight engine, counter-strategy generation.
Uses an in-memory DuckDB instance to avoid touching production data.
"""
import json
import pytest
import duckdb
from unittest.mock import patch

from app.data.sample_generator import generate_match, TEAMS, ROSTERS
from app.core import database


@pytest.fixture(autouse=True)
def in_memory_db(tmp_path):
    """Replace the global DB connection with an in-memory instance for each test."""
    conn = duckdb.connect(":memory:")
    with patch.object(database, "_conn", conn):
        from app.core.database import _init_schema
        _init_schema(conn)
        yield conn
    conn.close()


@pytest.fixture
def seeded_db(in_memory_db, tmp_path):
    """Seed the in-memory DB with generated sample data."""
    from app.data.sample_generator import generate_sample_dataset
    from app.data.ingest import ingest_directory

    sample_dir = str(tmp_path / "samples")
    generate_sample_dataset(sample_dir, num_matches=10)
    result = ingest_directory(sample_dir)
    assert result.matches_loaded > 0, f"No matches loaded. Errors: {result.errors}"
    return in_memory_db


# --- Ingestion Tests ---

class TestIngestion:
    def test_sample_generation_produces_valid_json(self, tmp_path):
        from app.data.sample_generator import generate_sample_dataset
        generate_sample_dataset(str(tmp_path), num_matches=3)
        files = list(tmp_path.glob("*.json"))
        assert len(files) == 3
        for f in files:
            data = json.loads(f.read_text())
            assert "id" in data
            assert "teams" in data
            assert len(data["teams"]) == 2

    def test_ingest_populates_teams(self, seeded_db):
        count = seeded_db.execute("SELECT COUNT(*) FROM teams").fetchone()[0]
        assert count > 0

    def test_ingest_populates_rounds(self, seeded_db):
        count = seeded_db.execute("SELECT COUNT(*) FROM rounds").fetchone()[0]
        assert count > 0

    def test_ingest_populates_player_stats(self, seeded_db):
        count = seeded_db.execute("SELECT COUNT(*) FROM player_round_stats").fetchone()[0]
        assert count > 0

    def test_ingest_idempotent(self, seeded_db, tmp_path):
        """Re-ingesting the same files should not duplicate records."""
        from app.data.ingest import ingest_directory
        count_before = seeded_db.execute("SELECT COUNT(*) FROM rounds").fetchone()[0]
        ingest_directory(str(tmp_path / "samples"))
        count_after = seeded_db.execute("SELECT COUNT(*) FROM rounds").fetchone()[0]
        assert count_before == count_after

    def test_ingest_missing_directory_returns_error(self):
        from app.data.ingest import ingest_directory
        result = ingest_directory("/nonexistent/path")
        assert result.files_processed == 0
        assert len(result.errors) > 0


# --- Profiling Tests ---

class TestProfiling:
    def test_get_all_teams_returns_list(self, seeded_db):
        from app.services.profiling import get_all_teams
        teams = get_all_teams()
        assert isinstance(teams, list)
        assert len(teams) > 0

    def test_team_profile_has_required_fields(self, seeded_db):
        from app.services.profiling import get_all_teams, get_team_profile
        teams = get_all_teams()
        profile = get_team_profile(teams[0].team_id)
        assert profile is not None
        assert profile.maps_played >= 0
        assert 0.0 <= profile.map_win_rate <= 1.0
        assert 0.0 <= profile.attack_win_rate <= 1.0
        assert 0.0 <= profile.defense_win_rate <= 1.0

    def test_team_profile_not_found_returns_none(self, seeded_db):
        from app.services.profiling import get_team_profile
        assert get_team_profile("nonexistent_team") is None

    def test_player_profile_has_valid_kd(self, seeded_db):
        from app.services.profiling import get_all_teams, get_player_profile
        from app.core.database import get_db
        conn = get_db()
        teams = get_all_teams()
        player = conn.execute(
            "SELECT player_id FROM players WHERE team_id = ? LIMIT 1", [teams[0].team_id]
        ).fetchone()
        if player:
            profile = get_player_profile(player[0])
            assert profile is not None
            assert profile.kd_ratio >= 0
            assert profile.rounds_played >= 0

    def test_agent_pick_rates_sum_to_one(self, seeded_db):
        from app.services.profiling import get_all_teams, get_team_profile
        teams = get_all_teams()
        profile = get_team_profile(teams[0].team_id)
        if profile and profile.top_agents:
            total = sum(a.pick_rate for a in profile.top_agents)
            # Top agents are a subset, so total <= 1.0 (approximately)
            assert total <= 1.01


# --- Foresight Tests ---

class TestForesight:
    def test_tendencies_return_list(self, seeded_db):
        from app.services.profiling import get_all_teams
        from app.services.foresight import get_team_tendencies
        teams = get_all_teams()
        tendencies = get_team_tendencies(teams[0].team_id)
        assert isinstance(tendencies, list)

    def test_tendency_probabilities_in_range(self, seeded_db):
        from app.services.profiling import get_all_teams
        from app.services.foresight import get_team_tendencies
        teams = get_all_teams()
        tendencies = get_team_tendencies(teams[0].team_id)
        for t in tendencies:
            assert 0.0 <= t.probability <= 1.0, f"{t.tendency}: {t.probability}"

    def test_confidence_labels_valid(self, seeded_db):
        from app.services.profiling import get_all_teams
        from app.services.foresight import get_team_tendencies
        teams = get_all_teams()
        tendencies = get_team_tendencies(teams[0].team_id)
        valid_labels = {"high", "medium", "low"}
        for t in tendencies:
            assert t.confidence in valid_labels


# --- Counter-Strategy Tests ---

class TestCounterStrategy:
    def test_counter_plan_generates_for_known_team(self, seeded_db):
        from app.services.profiling import get_all_teams
        from app.services.counter_strategy import generate_counter_plan
        teams = get_all_teams()
        plan = generate_counter_plan(teams[0].team_id)
        assert plan is not None
        assert plan.opponent_team
        assert isinstance(plan.counter_strategies, list)
        assert isinstance(plan.vulnerabilities, list)

    def test_counter_plan_returns_none_for_unknown_team(self, seeded_db):
        from app.services.counter_strategy import generate_counter_plan
        assert generate_counter_plan("ghost_team_xyz") is None

    def test_preparation_brief_contains_disclaimer(self, seeded_db):
        from app.services.profiling import get_all_teams
        from app.services.counter_strategy import generate_counter_plan
        teams = get_all_teams()
        plan = generate_counter_plan(teams[0].team_id)
        assert plan is not None
        assert "DISCLAIMER" in plan.preparation_brief
