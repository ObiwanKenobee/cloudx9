import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { api } from '../lib/api'
import type { TeamSummary, PlayerProfile } from '../types/api'
import { StatCard } from '../components/StatCard'

const COLORS = ['#00d4ff', '#f0b429', '#7c3aed', '#10b981', '#ef4444']

export function PlayerProfiles() {
  const { playerId } = useParams()
  const navigate = useNavigate()
  const [teams, setTeams] = useState<TeamSummary[]>([])
  const [selectedTeam, setSelectedTeam] = useState('')
  const [players, setPlayers] = useState<{ player_id: string; ign: string; role: string | null }[]>([])
  const [profile, setProfile] = useState<PlayerProfile | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    api.teams.list().then(t => {
      setTeams(t)
      if (t.length > 0) setSelectedTeam(t[0].team_id)
    })
  }, [])

  useEffect(() => {
    if (!selectedTeam) return
    api.players.byTeam(selectedTeam).then(setPlayers)
  }, [selectedTeam])

  useEffect(() => {
    if (!playerId) return
    setLoading(true)
    api.players.profile(playerId)
      .then(setProfile)
      .catch(() => setProfile(null))
      .finally(() => setLoading(false))
  }, [playerId])

  return (
    <div className="p-8 max-w-6xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-white mb-1">Player Profiles</h1>
        <p className="text-slate-400 text-sm">Individual behavioral analysis and performance tendencies</p>
      </div>

      <div className="flex gap-6">
        {/* Sidebar */}
        <div className="w-52 shrink-0 space-y-4">
          <div>
            <div className="section-title">Team</div>
            <div className="space-y-1">
              {teams.map(t => (
                <button
                  key={t.team_id}
                  onClick={() => setSelectedTeam(t.team_id)}
                  className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors
                    ${selectedTeam === t.team_id
                      ? 'bg-cyan-oracle/10 text-cyan-oracle border border-cyan-oracle/20'
                      : 'text-slate-400 hover:text-white hover:bg-navy-700'}`}
                >
                  {t.name}
                </button>
              ))}
            </div>
          </div>

          {players.length > 0 && (
            <div>
              <div className="section-title">Players</div>
              <div className="space-y-1">
                {players.map(p => (
                  <button
                    key={p.player_id}
                    onClick={() => navigate(`/players/${p.player_id}`)}
                    className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors
                      ${playerId === p.player_id
                        ? 'bg-cyan-oracle/10 text-cyan-oracle border border-cyan-oracle/20'
                        : 'text-slate-400 hover:text-white hover:bg-navy-700'}`}
                  >
                    <div className="font-medium">{p.ign}</div>
                    {p.role && <div className="text-xs opacity-60 capitalize">{p.role}</div>}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Profile */}
        <div className="flex-1 min-w-0">
          {!playerId && (
            <div className="card flex items-center justify-center h-64 text-slate-500">
              Select a player to view their profile
            </div>
          )}

          {loading && (
            <div className="card flex items-center justify-center h-64 text-slate-500">
              Loading profile...
            </div>
          )}

          {profile && !loading && (
            <div className="space-y-5">
              <div className="card">
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h2 className="text-xl font-bold text-white">{profile.ign}</h2>
                    <div className="flex items-center gap-2 mt-1">
                      {profile.role && <span className="badge-cyan capitalize">{profile.role}</span>}
                      <span className="text-slate-500 text-xs">
                        {profile.rounds_played} rounds · {profile.maps_played} maps
                      </span>
                    </div>
                  </div>
                </div>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  <StatCard label="K/D Ratio" value={profile.kd_ratio} accent={profile.kd_ratio >= 1 ? 'green' : 'red'} />
                  <StatCard label="Avg Kills" value={profile.avg_kills} />
                  <StatCard label="First Kill Rate" value={`${(profile.first_kill_rate * 100).toFixed(1)}%`} accent="gold" />
                  <StatCard label="First Death Rate" value={`${(profile.first_death_rate * 100).toFixed(1)}%`} accent="red" />
                </div>
              </div>

              <div className="grid md:grid-cols-2 gap-5">
                <div className="card">
                  <div className="section-title">Agent Pool</div>
                  <ResponsiveContainer width="100%" height={180}>
                    <BarChart data={profile.top_agents} layout="vertical">
                      <XAxis type="number" domain={[0, 1]} tickFormatter={v => `${(v * 100).toFixed(0)}%`}
                        tick={{ fill: '#94a3b8', fontSize: 10 }} />
                      <YAxis type="category" dataKey="agent" tick={{ fill: '#94a3b8', fontSize: 11 }} width={65} />
                      <Tooltip
                        formatter={(v: number) => [`${(v * 100).toFixed(1)}%`, 'Pick Rate']}
                        contentStyle={{ background: '#0d1829', border: '1px solid #1a2d4a', borderRadius: 8 }}
                        labelStyle={{ color: '#fff' }}
                      />
                      <Bar dataKey="pick_rate" radius={[0, 4, 4, 0]}>
                        {profile.top_agents.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <div className="card">
                  <div className="section-title">Weapon Preferences</div>
                  <ResponsiveContainer width="100%" height={180}>
                    <BarChart data={profile.top_weapons} layout="vertical">
                      <XAxis type="number" domain={[0, 1]} tickFormatter={v => `${(v * 100).toFixed(0)}%`}
                        tick={{ fill: '#94a3b8', fontSize: 10 }} />
                      <YAxis type="category" dataKey="weapon" tick={{ fill: '#94a3b8', fontSize: 11 }} width={65} />
                      <Tooltip
                        formatter={(v: number) => [`${(v * 100).toFixed(1)}%`, 'Usage Rate']}
                        contentStyle={{ background: '#0d1829', border: '1px solid #1a2d4a', borderRadius: 8 }}
                        labelStyle={{ color: '#fff' }}
                      />
                      <Bar dataKey="usage_rate" radius={[0, 4, 4, 0]}>
                        {profile.top_weapons.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
