"""
Foresight Engine — Predictive Tendency Analysis

Uses statistical modeling to estimate opponent behavioral tendencies.
All predictions are grounded in observed historical data.
"""
import math
from app.core.database import get_db
from app.models.schemas import TendencyPrediction


def _confidence_label(n: int) -> str:
    if n >= 50:
        return "high"
    if n >= 20:
        return "medium"
    return "low"


def _wilson_lower_bound(successes: int, total: int, z: float = 1.645) -> float:
    """Wilson score interval lower bound — conservative probability estimate."""
    if total == 0:
        return 0.0
    p = successes / total
    denominator = 1 + z ** 2 / total
    centre = p + z ** 2 / (2 * total)
    spread = z * math.sqrt(p * (1 - p) / total + z ** 2 / (4 * total ** 2))
    return round((centre - spread) / denominator, 3)


def get_team_tendencies(team_id: str, map_name: str | None = None,
                        context: str = "both") -> list[TendencyPrediction]:
    conn = get_db()
    tendencies: list[TendencyPrediction] = []

    map_filter = "AND ma.name = ?" if map_name else ""
    params_base = [team_id, team_id]
    if map_name:
        params_base.append(map_name)

    # 1. Spike plant rate on attack
    plant_data = conn.execute(f"""
        SELECT
            COUNT(*) AS atk_rounds,
            SUM(CASE WHEN r.spike_planted THEN 1 ELSE 0 END) AS plants
        FROM rounds r
        JOIN maps ma ON r.map_id = ma.map_id
        JOIN matches m ON ma.match_id = m.match_id
        WHERE (m.team_a_id = ? OR m.team_b_id = ?)
          AND r.round_number <= 12
          {map_filter}
    """, params_base).fetchone()

    if plant_data and plant_data[0] > 0:
        atk_rounds, plants = plant_data
        rate = round((plants or 0) / atk_rounds, 3)
        lb = _wilson_lower_bound(plants or 0, atk_rounds)
        tendencies.append(TendencyPrediction(
            tendency="Spike Plant Rate (Attack)",
            probability=rate,
            confidence=_confidence_label(atk_rounds),
            supporting_rounds=atk_rounds,
            evidence=f"Plants spike in {plants}/{atk_rounds} attack rounds "
                     f"(conservative estimate: {lb:.1%})",
        ))

    # 2. Eco round win rate
    eco_data = conn.execute(f"""
        SELECT
            COUNT(*) AS eco_rounds,
            SUM(CASE WHEN r.winning_team_id = ? THEN 1 ELSE 0 END) AS eco_wins
        FROM rounds r
        JOIN maps ma ON r.map_id = ma.map_id
        JOIN matches m ON ma.match_id = m.match_id
        WHERE (m.team_a_id = ? OR m.team_b_id = ?)
          AND r.economy_type = 'eco'
          {map_filter}
    """, [team_id] + params_base).fetchone()

    if eco_data and eco_data[0] > 0:
        eco_rounds, eco_wins = eco_data
        rate = round((eco_wins or 0) / eco_rounds, 3)
        tendencies.append(TendencyPrediction(
            tendency="Eco Round Win Rate",
            probability=rate,
            confidence=_confidence_label(eco_rounds),
            supporting_rounds=eco_rounds,
            evidence=f"Wins {eco_wins}/{eco_rounds} eco rounds ({rate:.1%}). "
                     f"{'Above average — watch for eco aggression.' if rate > 0.25 else 'Below average — eco rounds are exploitable.'}",
        ))

    # 3. Force buy frequency
    force_data = conn.execute(f"""
        SELECT
            COUNT(*) AS total_rounds,
            SUM(CASE WHEN r.economy_type = 'force_buy' THEN 1 ELSE 0 END) AS force_rounds
        FROM rounds r
        JOIN maps ma ON r.map_id = ma.map_id
        JOIN matches m ON ma.match_id = m.match_id
        WHERE (m.team_a_id = ? OR m.team_b_id = ?)
          {map_filter}
    """, params_base).fetchone()

    if force_data and force_data[0] > 0:
        total, force = force_data
        rate = round((force or 0) / total, 3)
        tendencies.append(TendencyPrediction(
            tendency="Force Buy Frequency",
            probability=rate,
            confidence=_confidence_label(total),
            supporting_rounds=total,
            evidence=f"Force buys in {force}/{total} rounds ({rate:.1%}). "
                     f"{'High force buy tendency — expect unconventional loadouts.' if rate > 0.15 else 'Conservative economy management.'}",
        ))

    # 4. First kill rate (team-level aggression indicator)
    fk_data = conn.execute(f"""
        SELECT
            COUNT(*) AS rounds,
            SUM(CASE WHEN prs.first_kill AND prs.team_id = ? THEN 1 ELSE 0 END) AS fk_count
        FROM rounds r
        JOIN maps ma ON r.map_id = ma.map_id
        JOIN matches m ON ma.match_id = m.match_id
        JOIN player_round_stats prs ON prs.round_id = r.round_id
        WHERE (m.team_a_id = ? OR m.team_b_id = ?)
          {map_filter}
    """, [team_id] + params_base).fetchone()

    if fk_data and fk_data[0] > 0:
        rounds, fk_count = fk_data
        rate = round((fk_count or 0) / rounds, 3)
        tendencies.append(TendencyPrediction(
            tendency="First Kill Rate",
            probability=rate,
            confidence=_confidence_label(rounds),
            supporting_rounds=rounds,
            evidence=f"Secures first kill in {fk_count}/{rounds} rounds ({rate:.1%}). "
                     f"{'Aggressive opening style.' if rate > 0.55 else 'Reactive/passive opening style.'}",
        ))

    # 5. Clutch situation frequency (1vX)
    # Approximated as rounds where team had a player survive with 2+ enemy kills
    clutch_data = conn.execute(f"""
        SELECT
            COUNT(*) AS rounds,
            SUM(CASE WHEN r.winning_team_id = ? THEN 1 ELSE 0 END) AS wins
        FROM rounds r
        JOIN maps ma ON r.map_id = ma.map_id
        JOIN matches m ON ma.match_id = m.match_id
        WHERE (m.team_a_id = ? OR m.team_b_id = ?)
          AND r.win_condition = 'elimination'
          {map_filter}
    """, [team_id] + params_base).fetchone()

    if clutch_data and clutch_data[0] > 0:
        rounds, wins = clutch_data
        rate = round((wins or 0) / rounds, 3)
        tendencies.append(TendencyPrediction(
            tendency="Elimination Round Win Rate",
            probability=rate,
            confidence=_confidence_label(rounds),
            supporting_rounds=rounds,
            evidence=f"Wins {wins}/{rounds} elimination-condition rounds ({rate:.1%}).",
        ))

    return tendencies
