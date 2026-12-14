export interface TeamSummary {
  team_id: string
  name: string
  short_name: string | null
  region: string | null
}

export interface PlayerSummary {
  player_id: string
  ign: string
  team_id: string
  role: string | null
}

export interface AgentUsage {
  agent: string
  pick_count: number
  pick_rate: number
}

export interface WeaponUsage {
  weapon: string
  usage_count: number
  usage_rate: number
}

export interface RoundEconomy {
  economy_type: string
  round_count: number
  win_rate: number
}

export interface TeamProfile {
  team_id: string
  name: string
  region: string | null
  matches_played: number
  maps_played: number
  map_win_rate: number
  attack_win_rate: number
  defense_win_rate: number
  top_agents: AgentUsage[]
  economy_breakdown: RoundEconomy[]
  players: PlayerSummary[]
}

export interface PlayerProfile {
  player_id: string
  ign: string
  team_id: string
  role: string | null
  maps_played: number
  rounds_played: number
  avg_kills: number
  avg_deaths: number
  avg_assists: number
  kd_ratio: number
  first_kill_rate: number
  first_death_rate: number
  top_agents: AgentUsage[]
  top_weapons: WeaponUsage[]
}

export interface TendencyPrediction {
  tendency: string
  probability: number
  confidence: 'high' | 'medium' | 'low'
  supporting_rounds: number
  evidence: string
}

export interface CounterStrategy {
  title: string
  description: string
  rationale: string
  evidence_strength: 'strong' | 'moderate' | 'limited'
  drill_suggestion: string | null
}

export interface CounterPlan {
  opponent_team: string
  map: string | null
  context: string
  tendencies: TendencyPrediction[]
  vulnerabilities: string[]
  counter_strategies: CounterStrategy[]
  preparation_brief: string
  data_coverage: string
}

export interface CopilotMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface DataStatus {
  teams: number
  players: number
  matches: number
  maps: number
  rounds: number
  player_round_stats: number
  ability_events: number
}
