import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard, Users, User, Zap, Shield, MessageSquare, Database
} from 'lucide-react'

const NAV = [
  { to: '/', icon: LayoutDashboard, label: 'Command Center' },
  { to: '/teams', icon: Users, label: 'Opponent Intelligence' },
  { to: '/players', icon: User, label: 'Player Profiles' },
  { to: '/foresight', icon: Zap, label: 'Foresight Engine' },
  { to: '/counter-plan', icon: Shield, label: 'Counter-Strategy Lab' },
  { to: '/copilot', icon: MessageSquare, label: 'Coach Copilot' },
  { to: '/data', icon: Database, label: 'Data Management' },
]

export function Sidebar() {
  return (
    <aside className="w-60 shrink-0 bg-navy-900 border-r border-navy-700 flex flex-col h-screen sticky top-0">
      {/* Logo */}
      <div className="px-5 py-5 border-b border-navy-700">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-cyan-oracle/20 border border-cyan-oracle/40 flex items-center justify-center">
            <span className="text-cyan-oracle font-bold text-sm font-mono">O</span>
          </div>
          <div>
            <div className="text-white font-bold text-sm tracking-wider">ORACLE</div>
            <div className="text-slate-500 text-xs">Tactical Intelligence</div>
          </div>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-3 py-4 space-y-0.5 overflow-y-auto">
        {NAV.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) => isActive ? 'nav-item-active' : 'nav-item'}
          >
            <Icon size={16} />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="px-5 py-4 border-t border-navy-700">
        <div className="text-xs text-slate-500">
          Cloud9 × JetBrains Hackathon 2026
        </div>
      </div>
    </aside>
  )
}
