import { useEffect, useRef, useState } from 'react'
import { Send } from 'lucide-react'
import { api } from '../lib/api'
import type { TeamSummary, CopilotMessage } from '../types/api'

const SUGGESTIONS = [
  "What are their key tendencies?",
  "What are their main weaknesses?",
  "Give me a team overview.",
  "How do they perform on eco rounds?",
  "What agents do they rely on most?",
]

export function CoachCopilot() {
  const [teams, setTeams] = useState<TeamSummary[]>([])
  const [teamId, setTeamId] = useState('')
  const [messages, setMessages] = useState<CopilotMessage[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    api.teams.list().then(t => {
      setTeams(t)
      if (t.length > 0) setTeamId(t[0].team_id)
    })
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function send(text?: string) {
    const content = text ?? input.trim()
    if (!content || loading) return

    const userMsg: CopilotMessage = { role: 'user', content }
    const newMessages = [...messages, userMsg]
    setMessages(newMessages)
    setInput('')
    setLoading(true)

    try {
      const res = await api.copilot.chat(newMessages, teamId || undefined)
      setMessages(prev => [...prev, { role: 'assistant', content: res.reply }])
    } catch {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Unable to reach the ORACLE backend. Ensure the server is running.'
      }])
    } finally {
      setLoading(false)
    }
  }

  const selectedTeam = teams.find(t => t.team_id === teamId)

  return (
    <div className="p-8 max-w-4xl mx-auto flex flex-col h-[calc(100vh-2rem)]">
      <div className="mb-4">
        <h1 className="text-2xl font-bold text-white mb-1">Coach Intelligence Copilot</h1>
        <p className="text-slate-400 text-sm">
          Ask questions about opponents. Responses are grounded in verified platform data.
        </p>
      </div>

      {/* Team context selector */}
      <div className="card mb-4 flex items-center gap-3">
        <span className="text-xs text-slate-400 shrink-0">Context:</span>
        <div className="flex gap-2 flex-wrap">
          {teams.map(t => (
            <button
              key={t.team_id}
              onClick={() => setTeamId(t.team_id)}
              className={`px-2.5 py-1 rounded text-xs transition-colors
                ${teamId === t.team_id
                  ? 'bg-cyan-oracle/10 text-cyan-oracle border border-cyan-oracle/20'
                  : 'text-slate-400 border border-navy-700 hover:border-navy-600 hover:text-white'}`}
            >
              {t.name}
            </button>
          ))}
        </div>
        {selectedTeam && (
          <span className="text-xs text-slate-500 ml-auto">
            Analyzing: {selectedTeam.name}
          </span>
        )}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-4 mb-4 min-h-0">
        {messages.length === 0 && (
          <div className="text-center py-12">
            <div className="text-slate-500 mb-6 text-sm">
              Select a team above, then ask a question about their tendencies, weaknesses, or strategy.
            </div>
            <div className="flex flex-wrap gap-2 justify-center">
              {SUGGESTIONS.map(s => (
                <button
                  key={s}
                  onClick={() => send(s)}
                  className="px-3 py-1.5 rounded-lg text-xs border border-navy-700 text-slate-400
                             hover:border-cyan-oracle/30 hover:text-cyan-oracle transition-colors"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[80%] rounded-xl px-4 py-3 text-sm leading-relaxed
              ${m.role === 'user'
                ? 'bg-cyan-oracle/10 border border-cyan-oracle/20 text-white'
                : 'bg-navy-800 border border-navy-700 text-slate-200'}`}
            >
              {m.role === 'assistant' && (
                <div className="text-xs text-cyan-oracle font-medium mb-1.5">ORACLE</div>
              )}
              <div className="whitespace-pre-wrap">{m.content}</div>
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="bg-navy-800 border border-navy-700 rounded-xl px-4 py-3">
              <div className="text-xs text-cyan-oracle font-medium mb-1.5">ORACLE</div>
              <div className="flex gap-1">
                {[0, 1, 2].map(i => (
                  <div key={i} className="w-1.5 h-1.5 rounded-full bg-cyan-oracle animate-bounce"
                    style={{ animationDelay: `${i * 0.15}s` }} />
                ))}
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="flex gap-2">
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && !e.shiftKey && send()}
          placeholder="Ask about opponent tendencies, weaknesses, or strategy..."
          className="flex-1 bg-navy-800 border border-navy-700 rounded-xl px-4 py-3 text-sm text-white
                     placeholder-slate-500 focus:outline-none focus:border-cyan-oracle/50 transition-colors"
        />
        <button
          onClick={() => send()}
          disabled={!input.trim() || loading}
          className="btn-primary px-4 disabled:opacity-50"
        >
          <Send size={16} />
        </button>
      </div>
    </div>
  )
}
