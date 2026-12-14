"""
Counter-Strategy Lab — Tactical Response Generation

Translates observed opponent tendencies into actionable counter-strategies.
Every recommendation is traceable to supporting data.
"""
from app.core.database import get_db
from app.models.schemas import CounterPlan, CounterStrategy, TendencyPrediction
from app.services.foresight import get_team_tendencies
from app.services.profiling import get_team_profile


def generate_counter_plan(
    opponent_team_id: str,
    map_name: str | None = None,
    context: str = "both",
) -> CounterPlan | None:
    conn = get_db()

    team = conn.execute(
        "SELECT name FROM teams WHERE team_id = ?", [opponent_team_id]
    ).fetchone()
    if not team:
        return None

    profile = get_team_profile(opponent_team_id)
    tendencies = get_team_tendencies(opponent_team_id, map_name, context)

    vulnerabilities = _identify_vulnerabilities(profile, tendencies)
    counter_strategies = _generate_strategies(profile, tendencies, vulnerabilities)
    brief = _generate_brief(team[0], map_name, context, profile, tendencies, counter_strategies)

    data_coverage = (
        f"{profile.maps_played} maps, {profile.matches_played} matches"
        if profile else "insufficient data"
    )

    return CounterPlan(
        opponent_team=team[0],
        map=map_name,
        context=context,
        tendencies=tendencies,
        vulnerabilities=vulnerabilities,
        counter_strategies=counter_strategies,
        preparation_brief=brief,
        data_coverage=data_coverage,
    )


def _identify_vulnerabilities(profile, tendencies: list[TendencyPrediction]) -> list[str]:
    vulns: list[str] = []

    if not profile:
        return ["Insufficient data to identify vulnerabilities."]

    # Economy vulnerabilities
    for econ in profile.economy_breakdown:
        if econ.economy_type == "eco" and econ.win_rate < 0.20:
            vulns.append(
                f"Weak eco rounds: {econ.win_rate:.0%} win rate on eco — "
                "force them into economic disadvantage."
            )
        if econ.economy_type == "force_buy" and econ.win_rate < 0.35:
            vulns.append(
                f"Poor force buy conversion: {econ.win_rate:.0%} — "
                "deny full buys to keep them in force situations."
            )

    # Side imbalance
    if abs(profile.attack_win_rate - profile.defense_win_rate) > 0.15:
        weaker = "attack" if profile.attack_win_rate < profile.defense_win_rate else "defense"
        rate = min(profile.attack_win_rate, profile.defense_win_rate)
        vulns.append(
            f"Side imbalance: significantly weaker on {weaker} ({rate:.0%} win rate). "
            f"Exploit this in map veto and side selection."
        )

    # Tendency-based vulnerabilities
    for t in tendencies:
        if t.tendency == "Spike Plant Rate (Attack)" and t.probability < 0.45:
            vulns.append(
                f"Low spike plant rate ({t.probability:.0%}) — "
                "aggressive mid-round pressure may disrupt their attack execution."
            )
        if t.tendency == "First Kill Rate" and t.probability < 0.45:
            vulns.append(
                f"Below-average first kill rate ({t.probability:.0%}) — "
                "they tend to lose opening duels. Exploit with aggressive entry."
            )

    if not vulns:
        vulns.append("No significant statistical vulnerabilities identified in available data.")

    return vulns


def _generate_strategies(profile, tendencies: list[TendencyPrediction],
                         vulnerabilities: list[str]) -> list[CounterStrategy]:
    strategies: list[CounterStrategy] = []

    if not profile:
        return strategies

    # Economy disruption strategy
    eco_tendency = next((t for t in tendencies if "Eco" in t.tendency), None)
    if eco_tendency and eco_tendency.probability < 0.25:
        strategies.append(CounterStrategy(
            title="Economy Disruption Protocol",
            description="Force repeated eco rounds by winning pistol and anti-eco rounds consistently.",
            rationale=f"Opponent wins only {eco_tendency.probability:.0%} of eco rounds. "
                      "Sustained economic pressure compounds this weakness.",
            evidence_strength="strong" if eco_tendency.confidence == "high" else "moderate",
            drill_suggestion="Practice anti-eco setups: 3-1-1 spread with utility denial on likely rush paths.",
        ))

    # Side exploitation
    if profile.attack_win_rate < 0.45:
        strategies.append(CounterStrategy(
            title="Attack-Side Exploitation",
            description="Prioritize winning the map on attack. Use aggressive early-round information gathering.",
            rationale=f"Opponent's attack win rate is {profile.attack_win_rate:.0%} — below competitive average.",
            evidence_strength="strong" if profile.maps_played >= 10 else "moderate",
            drill_suggestion="Run aggressive A/B split executes to force reactive defense.",
        ))
    elif profile.defense_win_rate < 0.45:
        strategies.append(CounterStrategy(
            title="Defense-Side Exploitation",
            description="Win the map on defense. Use information-heavy setups and retake compositions.",
            rationale=f"Opponent's defense win rate is {profile.defense_win_rate:.0%}.",
            evidence_strength="strong" if profile.maps_played >= 10 else "moderate",
            drill_suggestion="Practice post-plant retake scenarios with utility timing.",
        ))

    # Agent composition counter
    if profile.top_agents:
        top_agent = profile.top_agents[0]
        if top_agent.pick_rate > 0.6:
            strategies.append(CounterStrategy(
                title=f"Counter {top_agent.agent} Dependency",
                description=f"Prepare specific counters to {top_agent.agent} utility and positioning.",
                rationale=f"{top_agent.agent} appears in {top_agent.pick_rate:.0%} of their rounds — "
                          "heavy reliance creates predictability.",
                evidence_strength="strong",
                drill_suggestion=f"Review {top_agent.agent} ability timings and practice counter-utility placement.",
            ))

    # First kill aggression counter
    fk_tendency = next((t for t in tendencies if "First Kill" in t.tendency), None)
    if fk_tendency and fk_tendency.probability > 0.58:
        strategies.append(CounterStrategy(
            title="Counter Aggressive Opening Style",
            description="Use off-angles, utility-first approaches, and delayed peeks to neutralize their opening aggression.",
            rationale=f"Opponent secures first kill in {fk_tendency.probability:.0%} of rounds — "
                      "they favor aggressive early duels.",
            evidence_strength="moderate",
            drill_suggestion="Practice utility-first site takes: smoke + flash before any player commits.",
        ))

    return strategies


def _generate_brief(team_name: str, map_name: str | None, context: str,
                    profile, tendencies: list[TendencyPrediction],
                    strategies: list[CounterStrategy]) -> str:
    map_str = f" on {map_name}" if map_name else ""
    context_str = f" ({context})" if context != "both" else ""

    lines = [
        f"ORACLE PREPARATION BRIEF — {team_name.upper()}{map_str}{context_str}",
        "",
        "OVERVIEW",
    ]

    if profile:
        lines.append(
            f"{team_name} has been analyzed across {profile.maps_played} maps "
            f"({profile.matches_played} matches). "
            f"Map win rate: {profile.map_win_rate:.0%}. "
            f"Attack: {profile.attack_win_rate:.0%} | Defense: {profile.defense_win_rate:.0%}."
        )
    else:
        lines.append("Insufficient match data for full profile.")

    lines += ["", "KEY TENDENCIES"]
    for t in tendencies[:4]:
        lines.append(f"• {t.tendency}: {t.probability:.0%} ({t.confidence} confidence, {t.supporting_rounds} rounds)")

    lines += ["", "IDENTIFIED VULNERABILITIES"]
    for v in strategies[:3]:
        lines.append(f"• {v.title}: {v.description}")

    lines += ["", "RECOMMENDED PREPARATION"]
    for s in strategies:
        lines.append(f"• {s.title} [{s.evidence_strength} evidence]")
        if s.drill_suggestion:
            lines.append(f"  Drill: {s.drill_suggestion}")

    lines += [
        "",
        "DISCLAIMER: These recommendations are based on statistical patterns in historical data. "
        "All tactical decisions remain subject to coaching judgment and real-time match conditions.",
    ]

    return "\n".join(lines)
