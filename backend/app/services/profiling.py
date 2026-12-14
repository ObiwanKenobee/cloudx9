"""
Opponent DNA — Behavioral Fingerprinting Service

Builds structured behavioral profiles from historical match data.
"""
from app.core.database import get_db
from app.models.schemas import (
    TeamProfile, PlayerProfile, TeamSummary, PlayerSummary,
    AgentUsage, WeaponUsage, RoundEconomy
)


def get_all_teams() -> list[TeamSummary]:
    conn = get_db()
    rows = conn.execute("""
        SELECT team_id, name, short_name, region FROM teams ORDER BY name
    """).fetchall()
    return [TeamSummary(team_id=r[0], name=r[1], short_name=r[2], region=r[3]) for r in rows]


def get_team_profile(team_id: str) -> TeamProfile | None:
    conn = get_db()

    team = conn.execute(
        "SELECT team_id, name, region FROM teams WHERE team_id = ?", [team_id]
    ).fetchone()
    if not team:
        return None

    # Match and map stats
    map_stats = conn.execute("""
        SELECT
            COUNT(DISTINCT ma.map_id) AS maps_played,
            COUNT(DISTINCT ma.match_id) AS matches_played,
            SUM(CASE WHEN ma.winner_id = ? THEN 1 ELSE 0 END) AS maps_won
        FROM maps ma
        JOIN matches m ON ma.match_id = m.match_id
        WHERE m.team_a_id = ? OR m.team_b_id = ?
    """, [team_id, team_id, team_id]).fetchone()

    maps_played = map_stats[0] or 0
    matches_played = map_stats[1] or 0
    maps_won = map_stats[2] or 0
    map_win_rate = maps_won / maps_played if maps_played > 0 else 0.0

    # Attack/defense win rates
    side_stats = conn.execute("""
        SELECT
            SUM(CASE WHEN r.round_number <= 12 AND r.winning_team_id = ? THEN 1 ELSE 0 END) AS atk_wins,
            SUM(CASE WHEN r.round_number <= 12 THEN 1 ELSE 0 END) AS atk_rounds,
            SUM(CASE WHEN r.round_number > 12 AND r.winning_team_id = ? THEN 1 ELSE 0 END) AS def_wins,
            SUM(CASE WHEN r.round_number > 12 THEN 1 ELSE 0 END) AS def_rounds
        FROM rounds r
        JOIN maps ma ON r.map_id = ma.map_id
        JOIN matches m ON ma.match_id = m.match_id
        WHERE m.team_a_id = ? OR m.team_b_id = ?
    """, [team_id, team_id, team_id, team_id]).fetchone()

    atk_wins, atk_rounds, def_wins, def_rounds = side_stats
    attack_win_rate = (atk_wins or 0) / (atk_rounds or 1)
    defense_win_rate = (def_wins or 0) / (def_rounds or 1)

    # Agent usage
    agent_rows = conn.execute("""
        SELECT agent, COUNT(*) AS picks
        FROM player_round_stats
        WHERE team_id = ? AND agent IS NOT NULL
        GROUP BY agent
        ORDER BY picks DESC
        LIMIT 8
    """, [team_id]).fetchall()

    total_agent_picks = sum(r[1] for r in agent_rows) or 1
    top_agents = [
        AgentUsage(agent=r[0], pick_count=r[1], pick_rate=round(r[1] / total_agent_picks, 3))
        for r in agent_rows
    ]

    # Economy breakdown
    econ_rows = conn.execute("""
        SELECT
            r.economy_type,
            COUNT(*) AS round_count,
            SUM(CASE WHEN r.winning_team_id = ? THEN 1 ELSE 0 END) AS wins
        FROM rounds r
        JOIN maps ma ON r.map_id = ma.map_id
        JOIN matches m ON ma.match_id = m.match_id
        WHERE (m.team_a_id = ? OR m.team_b_id = ?) AND r.economy_type IS NOT NULL
        GROUP BY r.economy_type
        ORDER BY round_count DESC
    """, [team_id, team_id, team_id]).fetchall()

    economy_breakdown = [
        RoundEconomy(
            economy_type=r[0],
            round_count=r[1],
            win_rate=round((r[2] or 0) / r[1], 3)
        )
        for r in econ_rows
    ]

    # Players
    player_rows = conn.execute(
        "SELECT player_id, ign, team_id, role FROM players WHERE team_id = ?", [team_id]
    ).fetchall()
    players = [PlayerSummary(player_id=r[0], ign=r[1], team_id=r[2], role=r[3]) for r in player_rows]

    return TeamProfile(
        team_id=team[0],
        name=team[1],
        region=team[2],
        matches_played=matches_played,
        maps_played=maps_played,
        map_win_rate=round(map_win_rate, 3),
        attack_win_rate=round(attack_win_rate, 3),
        defense_win_rate=round(defense_win_rate, 3),
        top_agents=top_agents,
        economy_breakdown=economy_breakdown,
        players=players,
    )


def get_player_profile(player_id: str) -> PlayerProfile | None:
    conn = get_db()

    player = conn.execute(
        "SELECT player_id, ign, team_id, role FROM players WHERE player_id = ?", [player_id]
    ).fetchone()
    if not player:
        return None

    stats = conn.execute("""
        SELECT
            COUNT(DISTINCT ma.map_id) AS maps_played,
            COUNT(*) AS rounds_played,
            AVG(prs.kills) AS avg_kills,
            AVG(prs.deaths) AS avg_deaths,
            AVG(prs.assists) AS avg_assists,
            SUM(CASE WHEN prs.first_kill THEN 1 ELSE 0 END) AS fk_count,
            SUM(CASE WHEN prs.first_death THEN 1 ELSE 0 END) AS fd_count
        FROM player_round_stats prs
        JOIN rounds r ON prs.round_id = r.round_id
        JOIN maps ma ON r.map_id = ma.map_id
        WHERE prs.player_id = ?
    """, [player_id]).fetchone()

    maps_played = stats[0] or 0
    rounds_played = stats[1] or 0
    avg_kills = round(stats[2] or 0, 2)
    avg_deaths = round(stats[3] or 0, 2)
    avg_assists = round(stats[4] or 0, 2)
    fk_count = stats[5] or 0
    fd_count = stats[6] or 0
    kd_ratio = round(avg_kills / avg_deaths, 2) if avg_deaths > 0 else avg_kills
    fk_rate = round(fk_count / rounds_played, 3) if rounds_played > 0 else 0.0
    fd_rate = round(fd_count / rounds_played, 3) if rounds_played > 0 else 0.0

    agent_rows = conn.execute("""
        SELECT agent, COUNT(*) AS picks
        FROM player_round_stats
        WHERE player_id = ? AND agent IS NOT NULL
        GROUP BY agent ORDER BY picks DESC LIMIT 5
    """, [player_id]).fetchall()

    total_picks = sum(r[1] for r in agent_rows) or 1
    top_agents = [
        AgentUsage(agent=r[0], pick_count=r[1], pick_rate=round(r[1] / total_picks, 3))
        for r in agent_rows
    ]

    weapon_rows = conn.execute("""
        SELECT weapon_primary, COUNT(*) AS uses
        FROM player_round_stats
        WHERE player_id = ? AND weapon_primary IS NOT NULL
        GROUP BY weapon_primary ORDER BY uses DESC LIMIT 5
    """, [player_id]).fetchall()

    total_weapon = sum(r[1] for r in weapon_rows) or 1
    top_weapons = [
        WeaponUsage(weapon=r[0], usage_count=r[1], usage_rate=round(r[1] / total_weapon, 3))
        for r in weapon_rows
    ]

    return PlayerProfile(
        player_id=player[0],
        ign=player[1],
        team_id=player[2],
        role=player[3],
        maps_played=maps_played,
        rounds_played=rounds_played,
        avg_kills=avg_kills,
        avg_deaths=avg_deaths,
        avg_assists=avg_assists,
        kd_ratio=kd_ratio,
        first_kill_rate=fk_rate,
        first_death_rate=fd_rate,
        top_agents=top_agents,
        top_weapons=top_weapons,
    )
