interface ConfidenceBadgeProps {
  level: 'high' | 'medium' | 'low'
}

const config = {
  high: { label: 'High Confidence', cls: 'badge-green' },
  medium: { label: 'Medium Confidence', cls: 'badge-gold' },
  low: { label: 'Low Confidence', cls: 'badge' },
}

export function ConfidenceBadge({ level }: ConfidenceBadgeProps) {
  const { label, cls } = config[level]
  return <span className={cls}>{label}</span>
}
