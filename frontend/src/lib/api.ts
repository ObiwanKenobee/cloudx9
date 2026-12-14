import type {
  TeamSummary, TeamProfile, PlayerProfile,
  TendencyPrediction, CounterPlan, CopilotMessage, DataStatus
} from '../types/api'

const BASE = '/api'

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`)
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`)
  return res.json()
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`)
  return res.json()
}

export const api = {
  teams: {
    list: () => get<TeamSummary[]>('/teams/'),
    profile: (id: string) => get<TeamProfile>(`/teams/${id}`),
  },
  players: {
    profile: (id: string) => get<PlayerProfile>(`/players/${id}`),
    byTeam: (teamId: string) => get<{ player_id: string; ign: string; role: string | null }[]>(`/players/team/${teamId}`),
  },
  foresight: {
    tendencies: (teamId: string, map?: string) =>
      get<TendencyPrediction[]>(`/foresight/${teamId}${map ? `?map=${encodeURIComponent(map)}` : ''}`),
  },
  counterPlan: {
    generate: (teamId: string, map?: string, context = 'both') =>
      get<CounterPlan>(`/counter-plan/${teamId}?context=${context}${map ? `&map=${encodeURIComponent(map)}` : ''}`),
  },
  copilot: {
    chat: (messages: CopilotMessage[], teamId?: string, playerId?: string) =>
      post<{ reply: string; sources: string[] }>('/copilot/', { messages, team_id: teamId, player_id: playerId }),
  },
  data: {
    status: () => get<DataStatus>('/data/status'),
    seedSample: (numMatches = 30) =>
      post<{ matches_loaded: number; rounds_loaded: number; errors: string[] }>(
        `/data/ingest/sample?num_matches=${numMatches}`, {}
      ),
  },
}
