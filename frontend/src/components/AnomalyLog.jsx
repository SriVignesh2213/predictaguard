import React from 'react'

const styles = {
  wrapper: {
    background: '#141414',
    border: '1px solid #2a2a2a',
    padding: '16px',
    borderRadius: '0',
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '12px',
  },
  title: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '12px',
    fontWeight: 500,
    textTransform: 'uppercase',
    letterSpacing: '0.08em',
    color: '#8a8a8a',
  },
  liveBadge: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '9px',
    fontWeight: 600,
    letterSpacing: '0.1em',
    color: '#22cc77',
    border: '1px solid #22cc77',
    padding: '1px 6px',
    borderRadius: '2px',
  },
  row: {
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
    height: '32px',
    borderBottom: '1px solid #1f1f1f',
    padding: '0 4px',
  },
  dot: (isAnomaly) => ({
    width: '6px',
    height: '6px',
    borderRadius: '50%',
    background: isAnomaly ? '#ff4444' : '#22cc77',
    flexShrink: 0,
  }),
  machine: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '12px',
    color: '#f0f0f0',
    flex: 1,
    overflow: 'hidden',
    textOverflow: 'ellipsis',
    whiteSpace: 'nowrap',
  },
  score: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '11px',
    color: '#8a8a8a',
    flexShrink: 0,
  },
  time: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '11px',
    color: '#4a4a4a',
    flexShrink: 0,
  },
  empty: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '11px',
    textTransform: 'uppercase',
    color: '#4a4a4a',
    textAlign: 'center',
    padding: '20px 0',
  },
}

function formatTime(ts) {
  if (!ts) return '--:--:--'
  try {
    const d = new Date(ts)
    return d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  } catch { return '--:--:--' }
}

export default function AnomalyLog({ anomalyLog }) {
  const events = (anomalyLog || []).slice(0, 10)

  return (
    <div style={styles.wrapper}>
      <div style={styles.header}>
        <span style={styles.title}>Anomaly Log</span>
        <span style={styles.liveBadge}>LIVE</span>
      </div>

      {events.length === 0 ? (
        <div style={styles.empty}>No anomalies detected</div>
      ) : (
        events.map((ev, i) => (
          <div key={i} style={styles.row}>
            <div style={styles.dot(ev.is_anomaly)} />
            <span style={styles.machine}>{ev.machine_id}</span>
            <span style={styles.score}>{(ev.anomaly_score * 100).toFixed(1)}</span>
            <span style={styles.time}>{formatTime(ev.timestamp)}</span>
          </div>
        ))
      )}
    </div>
  )
}
