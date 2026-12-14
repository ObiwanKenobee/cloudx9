import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Shield, ChevronDown, Download } from 'lucide-react'
import { api } from '../lib/api'
import type { TeamSummary, CounterPlan } from '../types/api'

const MAPS = ['', 'Ascent', 'Bind', 'Haven', 'Split', 'Icebox', 'Breeze', 'Fracture', 'Pearl', 'Lotus', 'Sunset', 'Abyss']

const evidenceColors = {
  strong: 'badge-green',
  moderate: 'badge-gold',
  limited: 'badge',
}

export function CounterStrategyLab() {
  const [searchParams] = useSearchParams()
  const [teams, setTeams] = useState<TeamSummary[]>([])
  const [teamId, setTeamId] = useState(searchParams.get('team') ?? '')
  const [map, setMap] = useState('')
  const [context, setContext] = useState('both')
  const [plan, setPlan] = useState<CounterPlan | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    api.teams.list().then(setTeams)
  }, [])

  async function generate() {
    if (!teamId) return
    setLoading(true)
    setError('')
    setPlan(null)
    try {
      const result = await api.counterPlan.generate(teamId, map || undefined, context)
      setPlan(result)
    } catch (e) {
      setError('Failed to generate counter plan. Ensure data is loaded.')
    } finally {
      setLoading(false)
    }
  }

  function exportBrief() {
    if (!plan) return
    const blob = new Blob([plan.preparation_brief], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `oracle-counterplan-${plan.opponent_team.replace(/\s+/g, '-').toLowerCase()}.txt`
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="p-8 max-w-5xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-white mb-1">Counter-Strategy Lab</h1>
        <p className="text-slate-400 text-sm">
          Evidence-backed tactical recommendations grounded in historical match data.
        </p>
      </div>

      {/* Controls */}
      <div className="card mb-6">
        <div className="section-title">Generate Counterplan</div>
        <div className="flex flex-wrap gap-3 items-end">
          <div className="flex-1 min-w-40">
            <label className="text-xs text-slate-400 mb-1 block">Opponent Team</label>
            <div className="relative">
              <select
                value={teamId}
                onChange={e => setTeamId(e.target.value)}
                className="w-full bg-navy-800 border border-navy-600 rounded-lg px-3 py-2 text-sm text-white appearance-none pr-8"
              >
                <option value="">Select team...</option>
                {teams.map(t => <option key={t.team_id} value={t.team_id}>{t.name}</option>)}
              </select>
              <ChevronDown size={14} className="absolute right-2.5 top-2.5 text-slate-400 pointer-events-none" />
            </div>
          </div>

          <div className="w-36">
            <label className="text-xs text-slate-400 mb-1 block">Map (optional)</label>
            <div className="relative">
              <select
                value={map}
                onChange={e => setMap(e.target.value)}
                className="w-full bg-navy-800 border border-navy-600 rounded-lg px-3 py-2 text-sm text-white appearance-none pr-8"
              >
                {MAPS.map(m => <option key={m} value={m}>{m || 'All Maps'}</option>)}
              </select>
              <ChevronDown size={14} className="absolute right-2.5 top-2.5 text-slate-400 pointer-events-none" />
            </div>
          </div>

          <div className="w-36">
            <label className="text-xs text-slate-400 mb-1 block">Context</label>
            <div className="relative">
              <select
                value={context}
                onChange={e => setContext(e.target.value)}
                className="w-full bg-navy-800 border border-navy-600 rounded-lg px-3 py-2 text-sm text-white appearance-none pr-8"
              >
                <option value="both">Both Sides</option>
                <option value="attack">Attack</option>
                <option value="defense">Defense</option>
              </select>
              <ChevronDown size={14} className="absolute right-2.5 top-2.5 text-slate-400 pointer-events-none" />
            </div>
          </div>

          <button
            onClick={generate}
            disabled={!teamId || loading}
            className="btn-primary flex items-center gap-2 disabled:opacity-50"
          >
            <Shield size={15} />
            {loading ? 'Analyzing...' : 'Generate Counterplan'}
          </button>
        </div>
        {error && <p className="text-red-400 text-sm mt-3">{error}</p>}
      </div>

      {/* Results */}
      {plan && (
        <div className="space-y-5">
          {/* Header */}
          <div className="card">
            <div className="flex items-center justify-between mb-3">
              <div>
                <h2 className="text-lg font-bold text-white">
                  Counterplan: {plan.opponent_team}
                  {plan.map && <span className="text-slate-400 font-normal"> · {plan.map}</span>}
                </h2>
                <div className="text-xs text-slate-500 mt-0.5">Data coverage: {plan.data_coverage}</div>
              </div>
              <button onClick={exportBrief} className="btn-ghost flex items-center gap-1.5 text-xs">
                <Download size={13} /> Export Brief
              </button>
            </div>
          </div>

          {/* Tendencies */}
          <div className="card">
            <div className="section-title">Identified Tendencies</div>
            <div className="space-y-2">
              {plan.tendencies.map((t, i) => (
                <div key={i} className="flex items-center gap-3 py-2 border-b border-navy-700 last:border-0">
                  <div className="flex-1">
                    <div className="text-sm text-white">{t.tendency}</div>
                    <div className="text-xs text-slate-400 mt-0.5">{t.evidence}</div>
                  </div>
                  <div className="text-right">
                    <div className="text-lg font-bold font-mono text-cyan-oracle">
                      {(t.probability * 100).toFixed(0)}%
                    </div>
                    <div className={`text-xs confidence-${t.confidence}`}>{t.confidence}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Vulnerabilities */}
          <div className="card">
            <div className="section-title">Identified Vulnerabilities</div>
            <ul className="space-y-2">
              {plan.vulnerabilities.map((v, i) => (
                <li key={i} className="flex items-start gap-2 text-sm text-slate-300">
                  <span className="text-red-400 mt-0.5 shrink-0">▸</span>
                  {v}
                </li>
              ))}
            </ul>
          </div>

          {/* Counter strategies */}
          <div className="card">
            <div className="section-title">Counter-Strategies</div>
            <div className="space-y-4">
              {plan.counter_strategies.map((s, i) => (
                <div key={i} className="border border-navy-700 rounded-lg p-4">
                  <div className="flex items-start justify-between gap-3 mb-2">
                    <div className="text-white font-semibold">{s.title}</div>
                    <span className={evidenceColors[s.evidence_strength]}>
                      {s.evidence_strength} evidence
                    </span>
                  </div>
                  <p className="text-slate-300 text-sm mb-2">{s.description}</p>
                  <p className="text-slate-400 text-xs mb-2 italic">{s.rationale}</p>
                  {s.drill_suggestion && (
                    <div className="bg-navy-800 rounded px-3 py-2 text-xs text-cyan-oracle">
                      <span className="text-slate-400">Drill: </span>{s.drill_suggestion}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Disclaimer */}
          <div className="text-xs text-slate-500 italic px-1">
            These recommendations are based on statistical patterns in historical data.
            All tactical decisions remain subject to coaching judgment and real-time match conditions.
          </div>
        </div>
      )}
    </div>
  )
}
