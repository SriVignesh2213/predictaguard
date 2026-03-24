import React from 'react'
import useWebSocket from '../hooks/useWebSocket.js'

const styles = {
  wrapper: {
    background: '#141414',
    border: '1px solid #2a2a2a',
    padding: '12px 16px',
    borderRadius: '0',
    height: '200px',
    overflow: 'hidden',
    display: 'flex',
    flexDirection: 'column',
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '8px',
    flexShrink: 0,
  },
  title: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '12px',
    fontWeight: 500,
    textTransform: 'uppercase',
    letterSpacing: '0.08em',
    color: '#8a8a8a',
  },
  status: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    fontFamily: "'Barlow', sans-serif",
    fontSize: '9px',
    fontWeight: 600,
    letterSpacing: '0.1em',
  },
  dot: (connected) => ({
    width: '6px',
    height: '6px',
    borderRadius: '50%',
    background: connected ? '#22cc77' : '#ff4444',
  }),
  list: {
    flex: 1,
    overflow: 'hidden',
    display: 'flex',
    flexDirection: 'column',
    gap: '4px',
  },
  row: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '11px',
    color: '#4a4a4a',
    lineHeight: '20px',
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    padding: '4px 0',
    borderBottom: '1px dotted #1a1a1a',
  },
  healthDot: (score) => ({
    width: '6px',
    height: '6px',
    borderRadius: '50%',
    background: score >= 0.5 ? '#ff4444' : score >= 0.25 ? '#ff8800' : '#22cc77',
    flexShrink: 0,
  }),
}

function formatTime(ts) {
  if (!ts) return '--:--:--'
  try {
    const d = new Date(ts)
    return d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  } catch { return '--:--:--' }
}

function getStatusLabel(score) {
  if (score >= 0.5) return 'CRITICAL DEVIATION'
  if (score >= 0.25) return 'ELEVATED RISK'
  return 'NOMINAL'
}

export default function LiveFeed() {
  const { messages, isConnected } = useWebSocket()

  // Flatten array-of-arrays from WebSocket
  const rows = messages.flat().slice(0, 15) // Show slightly fewer items to match expanded height

  return (
    <div style={styles.wrapper}>
      <div style={styles.header}>
        <span style={styles.title}>Live Feed</span>
        <div style={styles.status}>
          <div style={styles.dot(isConnected)} />
          <span style={{ color: isConnected ? '#22cc77' : '#ff4444' }}>
            {isConnected ? 'WS CONNECTED' : 'RECONNECTING...'}
          </span>
        </div>
      </div>

      <div style={styles.list}>
        {rows.map((msg, i) => (
          <div key={i} style={styles.row} className="fade-in">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', minWidth: '70px' }}>
              <div style={styles.healthDot(msg.anomaly_score || 0)} />
              <span style={{ color: '#8a8a8a' }}>{formatTime(msg.timestamp)}</span>
            </div>
            <span style={{ color: '#f0f0f0', width: '130px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
              {msg.machine_id}
            </span>
            <span style={{ color: (msg.anomaly_score || 0) >= 0.25 ? '#ff4444' : '#4a4a4a', flex: 1, whiteSpace: 'nowrap', textOverflow: 'ellipsis', overflow: 'hidden' }}>
              {getStatusLabel(msg.anomaly_score || 0)}
            </span>
          </div>
        ))}
        {rows.length === 0 && (
          <div style={{ ...styles.row, justifyContent: 'center', padding: '20px 0' }}>
            Waiting for data...
          </div>
        )}
      </div>
    </div>
  )
}
