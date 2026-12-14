import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell } from 'recharts'
import { api } from '../lib/api'
import type { TeamSummary, TeamProfile } from '../types/api'
import { StatCard } from '../components/StatCard'

const AGENT_COLORS = ['#00d4ff', '#f0b429', '#7c3aed', '#10b981', '#ef4444', '#f97316', '#8b5cf6', '#06b6d4']

export function OpponentIntelligence() {
  const [teams, setTeams] = useState<TeamSummary[]>([])
  const [selected, setSelected] = useState<string | null>(null)
  const [profile, setProfile] = useState<TeamProfile | null>(null)
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    api.teams.list().then(setTeams).catch(() => null)
  }, [])

  useEffect(() => {
    if (!selected) return
    setLoading(true)
    api.teams.profile(selected)
      .then(setProfile)
      .catch(() => setProfile(null))
      .finally(() => setLoading(false))
  }, [selected])

  const radarData = profile ? [
    { metric: 'Map Win%', value: Math.round(profile.map_win_rate * 100) },
    { metric: 'Attack', value: Math.round(profile.attack_win_rate * 100) },
    { metric: 'Defense', value: Math.round(profile.defense_win_rate * 100) },
    { metric: 'Full Buy WR', value: Math.round((profile.economy_breakdown.find(e => e.economy_type === 'full_buy')?.win_rate ?? 0.5) * 100) },
    { metric: 'Eco WR', value: Math.round((profile.economy_breakdown.find(e => e.economy_type === 'eco')?.win_rate ?? 0.2) * 100) },
  ] : []

  return (
    <div className="p-8 max-w-6xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-white mb-1">Opponent Intelligence</h1>
        <p className="text-slate-400 text-sm">Behavioral fingerprinting and team profiles</p>
      </div>

      <div className="flex gap-6">
        {/* Team list */}
        <div className="w-52 shrink-0">
          <div className="section-title">Teams</div>
          <div className="space-y-1">
            {teams.length === 0 && (
              <p className="text-slate-500 text-sm">No teams loaded. Seed sample data first.</p>
            )}
            {teams.map(t => (
              <button
                key={t.team_id}
                onClick={() => setSelected(t.team_id)}
                className={`w-full text-left px-3 py-2.5 rounded-lg text-sm transition-colors
                  ${selected === t.team_id
                    ? 'bg-cyan-oracle/10 text-cyan-oracle border border-cyan-oracle/20'
                    : 'text-slate-400 hover:text-white hover:bg-navy-700'}`}
              >
                <div className="font-medium">{t.name}</div>
                {t.region && <div className="text-xs opacity-60">{t.region}</div>}
              </button>
            ))}
          </div>
        </div>

        {/* Profile panel */}
        <div className="flex-1 min-w-0">
          {!selected && (
            <div className="card flex items-center justify-center h-64 text-slate-500">
              Select a team to view their behavioral profile
            </div>
          )}

          {loading && (
            <div className="card flex items-center justify-center h-64 text-slate-500">
              Loading profile...
            </div>
          )}

          {profile && !loading && (
            <div className="space-y-5">
              {/* Header */}
              <div className="card">
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h2 className="text-xl font-bold text-white">{profile.name}</h2>
                    <div className="flex items-center gap-2 mt-1">
                      {profile.region && <span className="badge-cyan">{profile.region}</span>}
                      <span className="text-slate-500 text-xs">{profile.matches_played} matches · {profile.maps_played} maps</span>
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => navigate(`/foresight?team=${selected}`)}
                      className="btn-ghost text-xs"
                    >
                      Foresight →
                    </button>
                    <button
                      onClick={() => navigate(`/counter-plan?team=${selected}`)}
                      className="btn-primary text-xs"
                    >
                      Generate Counterplan
                    </button>
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-4">
                  <StatCard label="Map Win Rate" value={`${(profile.map_win_rate * 100).toFixed(0)}%`} />
                  <StatCard label="Attack Win Rate" value={`${(profile.attack_win_rate * 100).toFixed(0)}%`} accent="gold" />
                  <StatCard label="Defense Win Rate" value={`${(profile.defense_win_rate * 100).toFixed(0)}%`} accent="green" />
                </div>
              </div>

              <div className="grid md:grid-cols-2 gap-5">
                {/* Radar chart */}
                <div className="card">
                  <div className="section-title">Performance Radar</div>
                  <ResponsiveContainer width="100%" height={220}>
                    <RadarChart data={radarData}>
                      <PolarGrid stroke="#1a2d4a" />
                      <PolarAngleAxis dataKey="metric" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                      <Radar dataKey="value" stroke="#00d4ff" fill="#00d4ff" fillOpacity={0.15} strokeWidth={2} />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>

                {/* Agent usage */}
                <div className="card">
                  <div className="section-title">Agent Pool</div>
                  <ResponsiveContainer width="100%" height={220}>
                    <BarChart data={profile.top_agents} layout="vertical" margin={{ left: 10 }}>
                      <XAxis type="number" domain={[0, 1]} tickFormatter={v => `${(v * 100).toFixed(0)}%`}
                        tick={{ fill: '#94a3b8', fontSize: 10 }} />
                      <YAxis type="category" dataKey="agent" tick={{ fill: '#94a3b8', fontSize: 11 }} width={70} />
                      <Tooltip
                        formatter={(v: number) => [`${(v * 100).toFixed(1)}%`, 'Pick Rate']}
                        contentStyle={{ background: '#0d1829', border: '1px solid #1a2d4a', borderRadius: 8 }}
                        labelStyle={{ color: '#fff' }}
                      />
                      <Bar dataKey="pick_rate" radius={[0, 4, 4, 0]}>
                        {profile.top_agents.map((_, i) => (
                          <Cell key={i} fill={AGENT_COLORS[i % AGENT_COLORS.length]} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Economy breakdown */}
              <div className="card">
                <div className="section-title">Economy Win Rates</div>
                <div className="space-y-2">
                  {profile.economy_breakdown.map(e => (
                    <div key={e.economy_type} className="flex items-center gap-3">
                      <div className="w-24 text-xs text-slate-400 capitalize">{e.economy_type.replace('_', ' ')}</div>
                      <div className="flex-1 progress-bar">
                        <div
                          className="progress-fill"
                          style={{
                            width: `${e.win_rate * 100}%`,
                            background: e.win_rate > 0.5 ? '#10b981' : e.win_rate > 0.35 ? '#f0b429' : '#ef4444'
                          }}
                        />
                      </div>
                      <div className="w-12 text-right text-xs font-mono text-white">
                        {(e.win_rate * 100).toFixed(0)}%
                      </div>
                      <div className="w-20 text-right text-xs text-slate-500">
                        {e.round_count} rounds
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Players */}
              <div className="card">
                <div className="section-title">Roster</div>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
                  {profile.players.map(p => (
                    <button
                      key={p.player_id}
                      onClick={() => navigate(`/players/${p.player_id}`)}
                      className="card-sm text-left hover:border-cyan-oracle/30 transition-colors"
                    >
                      <div className="text-white font-medium text-sm">{p.ign}</div>
                      {p.role && <div className="text-xs text-slate-500 capitalize mt-0.5">{p.role}</div>}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
