"""
Coach Intelligence Copilot

Retrieval-grounded natural language interface for coaching queries.
Fetches verified platform data before generating any LLM response.
"""
import json
import logging
from openai import AsyncOpenAI

from app.core.config import settings
from app.models.schemas import CopilotRequest, CopilotResponse
from app.services.profiling import get_team_profile, get_player_profile
from app.services.foresight import get_team_tendencies
from app.services.counter_strategy import generate_counter_plan

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are ORACLE, an AI tactical intelligence assistant for professional VALORANT coaches.

You have access to verified match data and statistical analysis. Your role is to help coaches understand opponent behavioral patterns, identify tactical vulnerabilities, and prepare evidence-backed counter-strategies.

Rules:
- Only reference statistics and data provided in the context below.
- Never invent statistics, player names, or match outcomes.
- Clearly distinguish between observed facts, statistical estimates, and tactical hypotheses.
- Never guarantee that a strategy will succeed.
- Be concise, precise, and tactically focused.
- If data is insufficient, say so clearly.

Context data will be provided in each message."""


async def run_copilot(request: CopilotRequest) -> CopilotResponse:
    context_data = _gather_context(request)
    sources = list(context_data.keys())

    context_str = json.dumps(context_data, indent=2, default=str) if context_data else "No specific team/player context loaded."

    messages = [
        {"role": "system", "content": f"{SYSTEM_PROMPT}\n\nDATA CONTEXT:\n{context_str}"},
        *[{"role": m.role, "content": m.content} for m in request.messages],
    ]

    if not settings.llm_api_key:
        # Fallback: rule-based response when no LLM key is configured
        reply = _rule_based_response(request, context_data)
        return CopilotResponse(reply=reply, sources=sources)

    try:
        client = AsyncOpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
        response = await client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            max_tokens=800,
            temperature=0.3,
        )
        reply = response.choices[0].message.content or "No response generated."
    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        reply = _rule_based_response(request, context_data)

    return CopilotResponse(reply=reply, sources=sources)


def _gather_context(request: CopilotRequest) -> dict:
    context: dict = {}

    if request.team_id:
        profile = get_team_profile(request.team_id)
        if profile:
            context["team_profile"] = profile.model_dump()
            tendencies = get_team_tendencies(request.team_id)
            context["tendencies"] = [t.model_dump() for t in tendencies]

    if request.player_id:
        player = get_player_profile(request.player_id)
        if player:
            context["player_profile"] = player.model_dump()

    return context


def _rule_based_response(request: CopilotRequest, context: dict) -> str:
    """Fallback response when LLM is unavailable — uses retrieved data directly."""
    last_message = request.messages[-1].content.lower() if request.messages else ""

    if "tendency" in last_message or "tendencies" in last_message:
        tendencies = context.get("tendencies", [])
        if tendencies:
            lines = ["Based on historical data, here are the key tendencies:\n"]
            for t in tendencies[:4]:
                lines.append(
                    f"• **{t['tendency']}**: {t['probability']:.0%} "
                    f"({t['confidence']} confidence, {t['supporting_rounds']} rounds)\n"
                    f"  {t['evidence']}"
                )
            return "\n".join(lines)

    if "profile" in last_message or "overview" in last_message or "stats" in last_message:
        profile = context.get("team_profile")
        if profile:
            return (
                f"**{profile['name']}** — {profile['matches_played']} matches, "
                f"{profile['maps_played']} maps analyzed.\n\n"
                f"Map win rate: {profile['map_win_rate']:.0%} | "
                f"Attack: {profile['attack_win_rate']:.0%} | "
                f"Defense: {profile['defense_win_rate']:.0%}\n\n"
                f"Top agents: {', '.join(a['agent'] for a in profile['top_agents'][:3])}"
            )

    if "counter" in last_message or "strategy" in last_message or "weakness" in last_message:
        if request.team_id:
            plan = generate_counter_plan(request.team_id)
            if plan and plan.vulnerabilities:
                return (
                    f"Key vulnerabilities identified for {plan.opponent_team}:\n\n"
                    + "\n".join(f"• {v}" for v in plan.vulnerabilities[:3])
                    + f"\n\nData coverage: {plan.data_coverage}"
                )

    return (
        "I can help you analyze opponent tendencies, player profiles, and generate counter-strategies. "
        "Try asking: 'What are their key tendencies?' or 'What are their weaknesses?' "
        "Select a team from the sidebar to load their data into context."
    )
