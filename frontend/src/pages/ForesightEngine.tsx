import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts'
import { api } from '../lib/api'
import type { TeamSummary, TendencyPrediction } from '../types/api'
import { ConfidenceBadge } from '../components/ConfidenceBadge'

export function ForesightEngine() {
  const [searchParams] = useSearchParams()
  const [teams, setTeams] = useState<TeamSummary[]>([])
  const [selected, setSelected] = useState<string>(searchParams.get('team') ?? '')
  const [tendencies, setTendencies] = useState<TendencyPrediction[]>([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    api.teams.list().then(t => {
      setTeams(t)
      if (!selected && t.length > 0) setSelected(t[0].team_id)
    })
  }, [])

  useEffect(() => {
    if (!selected) return
    setLoading(true)
    api.foresight.tendencies(selected)
      .then(setTendencies)
      .catch(() => setTendencies([]))
      .finally(() => setLoading(false))
  }, [selected])

  const chartData = tendencies.map(t => ({
    name: t.tendency.replace(' Rate', '').replace(' Frequency', ''),
    probability: Math.round(t.probability * 100),
    confidence: t.confidence,
  }))

  return (
    <div className="p-8 max-w-5xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-white mb-1">Foresight Engine</h1>
        <p className="text-slate-400 text-sm">
          Statistical tendency analysis with Wilson confidence intervals.
          Probabilities are estimates, not guarantees.
        </p>
      </div>

      {/* Team selector */}
      <div className="flex gap-2 flex-wrap mb-6">
        {teams.map(t => (
          <button
            key={t.team_id}
            onClick={() => setSelected(t.team_id)}
            className={`px-3 py-1.5 rounded-lg text-sm transition-colors
              ${selected === t.team_id
                ? 'bg-cyan-oracle/10 text-cyan-oracle border border-cyan-oracle/20'
                : 'text-slate-400 hover:text-white border border-navy-700 hover:border-navy-600'}`}
          >
            {t.name}
          </button>
        ))}
      </div>

      {loading && <div className="card text-slate-500 text-center py-12">Analyzing tendencies...</div>}

      {!loading && tendencies.length === 0 && selected && (
        <div className="card text-slate-500 text-center py-12">
          No tendency data available. Load sample data from the Command Center.
        </div>
      )}

      {!loading && tendencies.length > 0 && (
        <div className="space-y-5">
          {/* Chart */}
          <div className="card">
            <div className="section-title">Tendency Overview</div>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData} margin={{ left: 0 }}>
                <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 10 }} />
                <YAxis domain={[0, 100]} tickFormatter={v => `${v}%`} tick={{ fill: '#94a3b8', fontSize: 10 }} />
                <Tooltip
                  formatter={(v: number) => [`${v}%`, 'Probability']}
                  contentStyle={{ background: '#0d1829', border: '1px solid #1a2d4a', borderRadius: 8 }}
                  labelStyle={{ color: '#fff' }}
                />
                <ReferenceLine y={50} stroke="#1a2d4a" strokeDasharray="4 4" />
                <Bar dataKey="probability" fill="#00d4ff" fillOpacity={0.8} radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Tendency cards */}
          <div className="space-y-3">
            {tendencies.map((t, i) => (
              <div key={i} className="card">
                <div className="flex items-start justify-between gap-4 mb-3">
                  <div>
                    <div className="text-white font-semibold">{t.tendency}</div>
                    <div className="text-slate-400 text-sm mt-1">{t.evidence}</div>
                  </div>
                  <div className="flex flex-col items-end gap-1.5 shrink-0">
                    <div className="text-2xl font-bold font-mono text-cyan-oracle">
                      {(t.probability * 100).toFixed(0)}%
                    </div>
                    <ConfidenceBadge level={t.confidence} />
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <div className="flex-1 progress-bar">
                    <div
                      className="progress-fill bg-cyan-oracle"
                      style={{ width: `${t.probability * 100}%` }}
                    />
                  </div>
                  <div className="text-xs text-slate-500">{t.supporting_rounds} rounds</div>
                </div>
              </div>
            ))}
          </div>

          <div className="text-xs text-slate-500 italic">
            Probabilities use Wilson score interval lower bounds for conservative estimation.
            All predictions are based on historical data and should inform, not replace, coaching judgment.
          </div>
        </div>
      )}
    </div>
  )
}
