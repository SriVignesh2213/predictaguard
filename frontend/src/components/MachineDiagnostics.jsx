import React from 'react'
import { useDomain } from '../context/DomainContext.jsx'

const styles = {
  wrapper: {
    background: '#141414',
    border: '1px solid #2a2a2a',
    padding: '16px',
    borderRadius: '0',
    height: '100%',
    display: 'flex',
    flexDirection: 'column',
  },
  title: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '12px',
    fontWeight: 500,
    textTransform: 'uppercase',
    letterSpacing: '0.08em',
    color: '#8a8a8a',
    marginBottom: '12px',
    display: 'flex',
    justifyContent: 'space-between',
  },
  sensorRow: {
    display: 'flex',
    justifyContent: 'space-between',
    padding: '8px 0',
    borderBottom: '1px solid #1f1f1f',
    fontFamily: "'JetBrains Mono', monospace",
  },
  sensorName: {
    fontSize: '11px',
    color: '#8a8a8a',
  },
  sensorValue: {
    fontSize: '11px',
    color: '#f0f0f0',
    fontWeight: 500,
  },
  statusIndicator: (isDeviating) => ({
    width: '6px',
    height: '6px',
    borderRadius: '50%',
    background: isDeviating ? '#ff4444' : '#22cc77',
    marginTop: '4px',
  }),
  insightBox: {
    marginTop: 'auto',
    padding: '12px',
    background: '#1c1c1c',
    borderLeft: '2px solid #ff4444',
  },
  insightText: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '11px',
    color: '#f0f0f0',
    lineHeight: 1.4,
  }
}

export default function MachineDiagnostics({ status }) {
  const { domainConfig, activeMachine } = useDomain()
  const sensors = domainConfig.sensors
  const units = domainConfig.units

  const latest = status?.latest_sensors || {}
  const anomalyScore = status?.anomaly?.anomaly_score ?? 0
  const isCritical = anomalyScore >= 0.5

  return (
    <div style={styles.wrapper}>
      <div style={styles.title}>
        <span>Diagnostic Details</span>
        <span style={{ color: '#f0f0f0' }}>{activeMachine}</span>
      </div>

      <div style={{ flex: 1 }}>
        {sensors.map((s, i) => {
          const val = latest[s]
          // Simple visual heuristic logic to flag top sensors in red when critical
          const isDeviating = isCritical && (i === 0 || i === 1 || i === sensors.length - 1)

          return (
            <div key={s} style={styles.sensorRow}>
              <div style={{ display: 'flex', gap: '8px' }}>
                <div style={styles.statusIndicator(isDeviating)} />
                <div style={styles.sensorName}>{s}</div>
              </div>
              <div style={styles.sensorValue}>
                {val !== undefined ? typeof val === 'number' ? val.toFixed(2) : val : '---'} <span style={{color: '#4a4a4a'}}>{units[i]}</span>
              </div>
            </div>
          )
        })}
      </div>

      {isCritical && (
        <div style={styles.insightBox}>
          <div style={{ color: '#ff4444', fontFamily: "'Barlow', sans-serif", fontSize: '10px', fontWeight: 600, marginBottom: '4px' }}>AI DIAGNOSTIC INSIGHT</div>
          <div style={styles.insightText}>
            {status?.anomaly?.description || 'Sensors show severe deviation from nominal operating parameters. Recommend immediate inspection.'}
          </div>
        </div>
      )}
      {!isCritical && anomalyScore > 0.15 && (
        <div style={{...styles.insightBox, borderLeftColor: '#cccc00'}}>
          <div style={{ color: '#cccc00', fontFamily: "'Barlow', sans-serif", fontSize: '10px', fontWeight: 600, marginBottom: '4px' }}>AI DIAGNOSTIC INSIGHT</div>
          <div style={styles.insightText}>
            Minor sensor drift detected. No immediate action required, but monitor closely.
          </div>
        </div>
      )}
      {!isCritical && anomalyScore <= 0.15 && (
        <div style={{...styles.insightBox, borderLeftColor: '#22cc77'}}>
          <div style={{ color: '#22cc77', fontFamily: "'Barlow', sans-serif", fontSize: '10px', fontWeight: 600, marginBottom: '4px' }}>AI DIAGNOSTIC INSIGHT</div>
          <div style={styles.insightText}>
            All sensors operating optimally within domain baselines. No issues detected.
          </div>
        </div>
      )}
    </div>
  )
}
