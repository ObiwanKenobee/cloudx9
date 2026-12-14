import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Zap, Shield, Users, Database, ArrowRight, AlertCircle } from 'lucide-react'
import { api } from '../lib/api'
import type { DataStatus } from '../types/api'
import { StatCard } from '../components/StatCard'

export function CommandCenter() {
  const [status, setStatus] = useState<DataStatus | null>(null)
  const [seeding, setSeeding] = useState(false)
  const [seedMsg, setSeedMsg] = useState('')

  useEffect(() => {
    api.data.status().then(setStatus).catch(() => null)
  }, [])

  async function handleSeed() {
    setSeeding(true)
    setSeedMsg('')
    try {
      const result = await api.data.seedSample(30)
      setSeedMsg(`Loaded ${result.matches_loaded} matches, ${result.rounds_loaded} rounds.`)
      const s = await api.data.status()
      setStatus(s)
    } catch (e) {
      setSeedMsg('Seed failed — is the backend running?')
    } finally {
      setSeeding(false)
    }
  }

  const hasData = status && status.matches > 0

  return (
    <div className="p-8 max-w-6xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <div className="badge-cyan mb-3">ORACLE v1.0</div>
        <h1 className="text-3xl font-bold text-white mb-2">Command Center</h1>
        <p className="text-slate-400 max-w-xl">
          AI-powered tactical intelligence for professional VALORANT coaching.
          Analyze opponents, discover patterns, generate counter-strategies.
        </p>
      </div>

      {/* Data status */}
      {!hasData && (
        <div className="card border-gold-oracle/30 bg-gold-oracle/5 mb-8 flex items-start gap-4">
          <AlertCircle className="text-gold-oracle mt-0.5 shrink-0" size={18} />
          <div>
            <div className="text-white font-medium mb-1">No match data loaded</div>
            <p className="text-slate-400 text-sm mb-3">
              Load sample data to explore ORACLE's capabilities, or ingest your GRID dataset.
            </p>
            <button onClick={handleSeed} disabled={seeding} className="btn-primary">
              {seeding ? 'Generating...' : 'Load Sample Data (30 matches)'}
            </button>
            {seedMsg && <p className="text-sm text-emerald-400 mt-2">{seedMsg}</p>}
          </div>
        </div>
      )}

      {/* Stats row */}
      {status && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <StatCard label="Teams" value={status.teams} />
          <StatCard label="Matches" value={status.matches} />
          <StatCard label="Rounds Analyzed" value={status.rounds.toLocaleString()} accent="gold" />
          <StatCard label="Player Stats" value={status.player_round_stats.toLocaleString()} accent="green" />
        </div>
      )}

      {/* Module cards */}
      <div className="grid md:grid-cols-2 gap-4">
        <ModuleCard
          to="/teams"
          icon={<Users size={20} className="text-cyan-oracle" />}
          title="Opponent Intelligence"
          description="Behavioral fingerprinting, agent preferences, economy patterns, and side performance."
          badge="Opponent DNA"
          enabled={hasData}
        />
        <ModuleCard
          to="/foresight"
          icon={<Zap size={20} className="text-gold-oracle" />}
          title="Foresight Engine"
          description="Statistical tendency analysis with Wilson confidence intervals and evidence tracking."
          badge="Predictive"
          enabled={hasData}
        />
        <ModuleCard
          to="/counter-plan"
          icon={<Shield size={20} className="text-violet-400" />}
          title="Counter-Strategy Lab"
          description="Evidence-backed tactical recommendations, vulnerability identification, and preparation briefs."
          badge="Generate Counterplan"
          enabled={hasData}
        />
        <ModuleCard
          to="/copilot"
          icon={<span className="text-cyan-oracle font-bold font-mono text-lg">AI</span>}
          title="Coach Copilot"
          description="Natural-language interface for scouting queries, grounded in verified platform data."
          badge="AI Copilot"
          enabled={true}
        />
      </div>
    </div>
  )
}

function ModuleCard({
  to, icon, title, description, badge, enabled
}: {
  to: string; icon: React.ReactNode; title: string
  description: string; badge: string; enabled: boolean | null
}) {
  return (
    <Link
      to={enabled ? to : '#'}
      className={`card group flex flex-col gap-3 transition-all duration-200
        ${enabled ? 'hover:border-cyan-oracle/40 hover:bg-navy-800 cursor-pointer' : 'opacity-50 cursor-not-allowed'}`}
    >
      <div className="flex items-center justify-between">
        <div className="w-9 h-9 rounded-lg bg-navy-800 border border-navy-600 flex items-center justify-center">
          {icon}
        </div>
        <span className="badge-cyan text-xs">{badge}</span>
      </div>
      <div>
        <div className="text-white font-semibold mb-1">{title}</div>
        <p className="text-slate-400 text-sm leading-relaxed">{description}</p>
      </div>
      {enabled && (
        <div className="flex items-center gap-1 text-cyan-oracle text-xs font-medium mt-auto">
          Open <ArrowRight size={12} />
        </div>
      )}
    </Link>
  )
}
