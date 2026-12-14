interface StatCardProps {
  label: string
  value: string | number
  sub?: string
  accent?: 'cyan' | 'gold' | 'green' | 'red'
}

const accentColors = {
  cyan: 'text-cyan-oracle',
  gold: 'text-gold-oracle',
  green: 'text-emerald-400',
  red: 'text-red-400',
}

export function StatCard({ label, value, sub, accent = 'cyan' }: StatCardProps) {
  return (
    <div className="card-sm">
      <div className="stat-label">{label}</div>
      <div className={`stat-value mt-1 ${accentColors[accent]}`}>{value}</div>
      {sub && <div className="text-xs text-slate-500 mt-0.5">{sub}</div>}
    </div>
  )
}
