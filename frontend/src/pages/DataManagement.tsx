import { useEffect, useState } from 'react'
import { Database, RefreshCw, Upload } from 'lucide-react'
import { api } from '../lib/api'
import type { DataStatus } from '../types/api'
import { StatCard } from '../components/StatCard'

export function DataManagement() {
  const [status, setStatus] = useState<DataStatus | null>(null)
  const [seeding, setSeeding] = useState(false)
  const [msg, setMsg] = useState('')
  const [numMatches, setNumMatches] = useState(30)

  const refresh = () => api.data.status().then(setStatus).catch(() => null)

  useEffect(() => { refresh() }, [])

  async function seed() {
    setSeeding(true)
    setMsg('')
    try {
      const r = await api.data.seedSample(numMatches)
      setMsg(`✓ Loaded ${r.matches_loaded} matches, ${r.rounds_loaded} rounds.${r.errors.length ? ` ${r.errors.length} errors.` : ''}`)
      await refresh()
    } catch {
      setMsg('✗ Seed failed — is the backend running?')
    } finally {
      setSeeding(false)
    }
  }

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-white mb-1">Data Management</h1>
        <p className="text-slate-400 text-sm">Ingest GRID match data or load sample data for demonstration.</p>
      </div>

      {/* Status */}
      {status && (
        <div className="mb-6">
          <div className="flex items-center justify-between mb-3">
            <div className="section-title">Database Status</div>
            <button onClick={refresh} className="btn-ghost flex items-center gap-1.5 text-xs">
              <RefreshCw size={12} /> Refresh
            </button>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <StatCard label="Teams" value={status.teams} />
            <StatCard label="Matches" value={status.matches} />
            <StatCard label="Maps" value={status.maps} />
            <StatCard label="Rounds" value={status.rounds.toLocaleString()} accent="gold" />
            <StatCard label="Players" value={status.players} />
            <StatCard label="Player Stats" value={status.player_round_stats.toLocaleString()} accent="green" />
            <StatCard label="Ability Events" value={status.ability_events.toLocaleString()} accent="violet" />
          </div>
        </div>
      )}

      {/* Sample data */}
      <div className="card mb-4">
        <div className="flex items-center gap-2 mb-3">
          <Database size={16} className="text-cyan-oracle" />
          <div className="text-white font-semibold">Load Sample Data</div>
        </div>
        <p className="text-slate-400 text-sm mb-4">
          Generate realistic VALORANT match data for demonstration. Uses the same schema as GRID data.
        </p>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <label className="text-xs text-slate-400">Matches:</label>
            <input
              type="number"
              value={numMatches}
              onChange={e => setNumMatches(Number(e.target.value))}
              min={5} max={100}
              className="w-16 bg-navy-800 border border-navy-600 rounded px-2 py-1 text-sm text-white text-center"
            />
          </div>
          <button onClick={seed} disabled={seeding} className="btn-primary disabled:opacity-50">
            {seeding ? 'Generating...' : 'Generate & Load'}
          </button>
        </div>
        {msg && (
          <p className={`text-sm mt-3 ${msg.startsWith('✓') ? 'text-emerald-400' : 'text-red-400'}`}>{msg}</p>
        )}
      </div>

      {/* GRID upload */}
      <div className="card">
        <div className="flex items-center gap-2 mb-3">
          <Upload size={16} className="text-gold-oracle" />
          <div className="text-white font-semibold">Upload GRID Match File</div>
        </div>
        <p className="text-slate-400 text-sm mb-4">
          Upload a GRID JSON match file directly. The pipeline normalizes it into the ORACLE schema.
        </p>
        <GRIDUploader onSuccess={refresh} />
      </div>
    </div>
  )
}

function GRIDUploader({ onSuccess }: { onSuccess: () => void }) {
  const [uploading, setUploading] = useState(false)
  const [msg, setMsg] = useState('')

  async function handleFile(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    setMsg('')
    const form = new FormData()
    form.append('file', file)
    try {
      const res = await fetch('/api/data/ingest/upload', { method: 'POST', body: form })
      const data = await res.json()
      setMsg(`✓ Loaded ${data.matches_loaded} matches, ${data.rounds_loaded} rounds.`)
      onSuccess()
    } catch {
      setMsg('✗ Upload failed.')
    } finally {
      setUploading(false)
      e.target.value = ''
    }
  }

  return (
    <div>
      <label className={`inline-flex items-center gap-2 btn-ghost border border-navy-600 cursor-pointer
        ${uploading ? 'opacity-50 pointer-events-none' : ''}`}>
        <Upload size={14} />
        {uploading ? 'Uploading...' : 'Choose JSON file'}
        <input type="file" accept=".json" onChange={handleFile} className="hidden" />
      </label>
      {msg && (
        <p className={`text-sm mt-2 ${msg.startsWith('✓') ? 'text-emerald-400' : 'text-red-400'}`}>{msg}</p>
      )}
    </div>
  )
}
