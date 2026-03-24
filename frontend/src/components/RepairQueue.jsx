import React from 'react'

const styles = {
  wrapper: {
    background: '#141414',
    border: '1px solid #2a2a2a',
    padding: '16px',
    borderRadius: '0',
  },
  title: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '12px',
    fontWeight: 500,
    textTransform: 'uppercase',
    letterSpacing: '0.08em',
    color: '#8a8a8a',
    marginBottom: '12px',
  },
  row: {
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
    padding: '6px 4px',
    borderBottom: '1px solid #1f1f1f',
  },
  priority: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '11px',
    fontWeight: 500,
    color: '#f0f0f0',
    width: '20px',
    textAlign: 'center',
    flexShrink: 0,
  },
  machine: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '12px',
    color: '#f0f0f0',
    flex: 1,
  },
  notes: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '10px',
    color: '#4a4a4a',
    flex: 2,
    overflow: 'hidden',
    textOverflow: 'ellipsis',
    whiteSpace: 'nowrap',
  },
  time: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '10px',
    color: '#4a4a4a',
    flexShrink: 0,
  },
  btn: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '10px',
    fontWeight: 600,
    padding: '2px 8px',
    border: '1px solid #3a3a3a',
    background: 'transparent',
    color: '#8a8a8a',
    cursor: 'pointer',
    borderRadius: '0',
    transition: 'background 0.15s',
    flexShrink: 0,
  },
  empty: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '11px',
    textTransform: 'uppercase',
    color: '#4a4a4a',
    textAlign: 'center',
    padding: '20px 0',
    letterSpacing: '0.1em',
  },
}

function formatTime(ts) {
  if (!ts) return ''
  try {
    const d = new Date(ts)
    return d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })
  } catch { return '' }
}

export default function RepairQueue({ repairQueue, onComplete }) {
  const pending = (repairQueue || []).filter(t => t.status === 'pending')

  return (
    <div style={styles.wrapper}>
      <div style={styles.title}>Repair Queue</div>

      {pending.length === 0 ? (
        <div style={styles.empty}>No Pending Tasks</div>
      ) : (
        pending.map(task => (
          <div key={task.task_id} style={styles.row}>
            <span style={styles.priority}>P{task.priority}</span>
            <span style={styles.machine}>{task.machine_id}</span>
            <span style={styles.notes}>{task.notes || '—'}</span>
            <span style={styles.time}>{formatTime(task.created_at)}</span>
            <button
              style={styles.btn}
              onClick={() => onComplete && onComplete(task.task_id)}
              onMouseOver={e => e.target.style.background = '#222222'}
              onMouseOut={e => e.target.style.background = 'transparent'}
            >
              DONE
            </button>
          </div>
        ))
      )}
    </div>
  )
}
