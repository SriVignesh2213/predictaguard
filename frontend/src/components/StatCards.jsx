import React from 'react'

const styles = {
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(4, 1fr)',
    gap: '1px',
  },
  card: {
    background: '#141414',
    border: '1px solid #2a2a2a',
    padding: '20px 24px',
    borderRadius: '0',
  },
  label: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '10px',
    fontWeight: 600,
    textTransform: 'uppercase',
    letterSpacing: '0.12em',
    color: '#4a4a4a',
    marginBottom: '8px',
  },
  value: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '36px',
    fontWeight: 500,
    color: '#f0f0f0',
    lineHeight: 1.1,
    marginBottom: '6px',
  },
  trend: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '11px',
    display: 'flex',
    alignItems: 'center',
    gap: '4px',
  },
}

function riskColor(level) {
  switch (level) {
    case 'CRITICAL': return '#ff4444'
    case 'HIGH':     return '#ff8800'
    case 'MEDIUM':   return '#cccc00'
    default:         return '#22cc77'
  }
}

export default function StatCards({ status, readings }) {
  const failureProb = status?.failure?.failure_prob ?? 0
  const riskLevel = status?.failure?.risk_level ?? 'LOW'
  const rulHours = status?.failure?.rul_hours ?? 999
  const readingCount = readings?.length ?? 0
  const anomalyScore = status?.anomaly?.anomaly_score ?? 0

  // Count pending repairs from repair queue
  const pendingRepairs = 0 // Will be passed as prop if needed

  return (
    <div style={styles.grid}>
      {/* Failure Probability */}
      <div style={styles.card}>
        <div style={styles.label}>Failure Probability</div>
        <div style={{ ...styles.value, color: riskColor(riskLevel) }}>
          {(failureProb * 100).toFixed(1)}%
        </div>
        <div style={{ ...styles.trend, color: riskColor(riskLevel) }}>
          {riskLevel === 'LOW' ? '↓' : '↑'} {riskLevel}
        </div>
      </div>

      {/* RUL */}
      <div style={styles.card}>
        <div style={styles.label}>Remaining Useful Life</div>
        <div style={styles.value}>
          {rulHours >= 999 ? '999+' : rulHours.toFixed(1)}
        </div>
        <div style={{ ...styles.trend, color: '#8a8a8a' }}>
          hours remaining
        </div>
      </div>

      {/* Readings */}
      <div style={styles.card}>
        <div style={styles.label}>Sensor Readings</div>
        <div style={styles.value}>{readingCount}</div>
        <div style={{ ...styles.trend, color: '#8a8a8a' }}>
          buffered in memory
        </div>
      </div>

      {/* Anomaly Score */}
      <div style={styles.card}>
        <div style={styles.label}>Anomaly Score</div>
        <div style={{
          ...styles.value,
          color: anomalyScore >= 0.5 ? '#ff4444' : anomalyScore >= 0.25 ? '#ff8800' : '#22cc77',
        }}>
          {(anomalyScore * 100).toFixed(1)}
        </div>
        <div style={{ ...styles.trend, color: '#8a8a8a' }}>
          {anomalyScore >= 0.5 ? '↑ critical' : anomalyScore >= 0.25 ? '↑ warning' : '↓ normal'}
        </div>
      </div>
    </div>
  )
}
