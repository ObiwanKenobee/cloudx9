from pydantic import BaseModel
from typing import Any


class TeamSummary(BaseModel):
    team_id: str
    name: str
    short_name: str | None
    region: str | None


class PlayerSummary(BaseModel):
    player_id: str
    ign: str
    team_id: str
    role: str | None


class AgentUsage(BaseModel):
    agent: str
    pick_count: int
    pick_rate: float


class WeaponUsage(BaseModel):
    weapon: str
    usage_count: int
    usage_rate: float


class RoundEconomy(BaseModel):
    economy_type: str
    round_count: int
    win_rate: float


class PlayerProfile(BaseModel):
    player_id: str
    ign: str
    team_id: str
    role: str | None
    maps_played: int
    rounds_played: int
    avg_kills: float
    avg_deaths: float
    avg_assists: float
    kd_ratio: float
    first_kill_rate: float
    first_death_rate: float
    top_agents: list[AgentUsage]
    top_weapons: list[WeaponUsage]


class TeamProfile(BaseModel):
    team_id: str
    name: str
    region: str | None
    matches_played: int
    maps_played: int
    map_win_rate: float
    attack_win_rate: float
    defense_win_rate: float
    top_agents: list[AgentUsage]
    economy_breakdown: list[RoundEconomy]
    players: list[PlayerSummary]


class TendencyPrediction(BaseModel):
    tendency: str
    probability: float
    confidence: str  # "high" | "medium" | "low"
    supporting_rounds: int
    evidence: str


class CounterStrategy(BaseModel):
    title: str
    description: str
    rationale: str
    evidence_strength: str  # "strong" | "moderate" | "limited"
    drill_suggestion: str | None


class CounterPlan(BaseModel):
    opponent_team: str
    map: str | None
    context: str  # "attack" | "defense" | "both"
    tendencies: list[TendencyPrediction]
    vulnerabilities: list[str]
    counter_strategies: list[CounterStrategy]
    preparation_brief: str
    data_coverage: str  # how many matches/rounds informed this


class CopilotMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class CopilotRequest(BaseModel):
    messages: list[CopilotMessage]
    team_id: str | None = None
    player_id: str | None = None


class CopilotResponse(BaseModel):
    reply: str
    sources: list[str] = []


class IngestionResult(BaseModel):
    files_processed: int
    matches_loaded: int
    rounds_loaded: int
    errors: list[str] = []
