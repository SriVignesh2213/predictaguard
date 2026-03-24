import React from 'react'

const styles = {
  wrapper: {
    background: '#141414',
    border: '1px solid #2a2a2a',
    padding: '24px',
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: '0',
  },
  center: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '28px',
    fontWeight: 500,
    textAnchor: 'middle',
  },
  riskBadge: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '10px',
    fontWeight: 600,
    textTransform: 'uppercase',
    letterSpacing: '0.08em',
    padding: '2px 8px',
    borderRadius: '2px',
    marginTop: '8px',
    display: 'inline-block',
  },
  rul: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '13px',
    color: '#8a8a8a',
    marginTop: '6px',
  },
  alert: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '10px',
    fontWeight: 600,
    color: '#ff4444',
    marginTop: '8px',
    animation: 'blink-alert 1s ease-in-out infinite',
  },
}

function arcColor(prob) {
  if (prob >= 0.75) return '#ff4444'
  if (prob >= 0.50) return '#ff8800'
  if (prob >= 0.30) return '#cccc00'
  return '#22cc77'
}

function riskBadgeStyle(level) {
  const colors = {
    CRITICAL: '#ff4444',
    HIGH: '#ff8800',
    MEDIUM: '#cccc00',
    LOW: '#22cc77',
  }
  const c = colors[level] || colors.LOW
  return {
    ...styles.riskBadge,
    color: c,
    border: `1px solid ${c}`,
  }
}

export default function FailureGauge({ status }) {
  const failureProb = status?.failure?.failure_prob ?? 0
  const riskLevel = status?.failure?.risk_level ?? 'LOW'
  const rulHours = status?.failure?.rul_hours ?? 999
  const pct = failureProb * 100

  // SVG semicircle gauge
  const cx = 100, cy = 90, r = 70
  const strokeWidth = 8
  // Semicircle: from 180° to 0° (left to right)
  const circumference = Math.PI * r
  const fillLength = circumference * failureProb
  const dashArray = `${fillLength} ${circumference - fillLength}`

  const color = arcColor(failureProb)

  return (
    <div style={styles.wrapper}>
      <svg width="200" height="120" viewBox="0 0 200 120">
        {/* Track arc */}
        <path
          d={`M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r} ${cy}`}
          fill="none"
          stroke="#1e1e1e"
          strokeWidth={strokeWidth}
        />
        {/* Fill arc */}
        <path
          d={`M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r} ${cy}`}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeDasharray={dashArray}
          strokeLinecap="round"
        />
        {/* Center text */}
        <text
          x={cx}
          y={cy - 10}
          textAnchor="middle"
          fill={color}
          style={{ ...styles.center, fill: color }}
        >
          {pct.toFixed(1)}%
        </text>
      </svg>

      <span style={riskBadgeStyle(riskLevel)}>{riskLevel}</span>
      <div style={styles.rul}>RUL: {rulHours >= 999 ? '999+' : rulHours.toFixed(1)}h</div>

      {failureProb >= 0.70 && (
        <div style={styles.alert} className="blink-alert">⚠ ALERT TRIGGERED</div>
      )}
    </div>
  )
}
