import React, { useEffect, useState } from 'react'
import { useDomain } from '../context/DomainContext.jsx'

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
  grid: {
    display: 'grid',
    gap: '1px',
  },
  headerCell: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '9px',
    fontWeight: 600,
    textTransform: 'uppercase',
    letterSpacing: '0.06em',
    color: '#4a4a4a',
    padding: '4px 6px',
    textAlign: 'center',
    overflow: 'hidden',
    textOverflow: 'ellipsis',
    whiteSpace: 'nowrap',
  },
  rowHeader: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '10px',
    fontWeight: 500,
    textTransform: 'uppercase',
    color: '#4a4a4a',
    padding: '4px 6px',
    display: 'flex',
    alignItems: 'center',
  },
  cell: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '10px',
    color: '#8a8a8a',
    width: '48px',
    height: '32px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    cursor: 'default',
    position: 'relative',
  },
}

function cellColor(health) {
  if (health >= 90) return '#0d2b1a'
  if (health >= 70) return '#2b2b0d'
  if (health >= 50) return '#2b1a0d'
  return '#2b0d0d'
}

export default function HealthHeatmap({ fetchAllStatus }) {
  const { domainConfig } = useDomain()
  const [statusMap, setStatusMap] = useState({})
  const [tooltip, setTooltip] = useState(null)

  useEffect(() => {
    const fetchData = async () => {
      if (fetchAllStatus) {
        const data = await fetchAllStatus()
        setStatusMap(data)
      }
    }
    fetchData()
    const timer = setInterval(fetchData, 3000)
    return () => clearInterval(timer)
  }, [fetchAllStatus])

  const machines = domainConfig.machines
  const sensors = domainConfig.sensors
  const cols = sensors.length + 1 // +1 for row header

  // Abbreviate sensor names
  const abbrev = (name) => {
    return name.split('_').map(w => w.slice(0, 4)).join('_').toUpperCase()
  }

  return (
    <div style={styles.wrapper}>
      <div style={styles.title}>Health Heatmap</div>
      <div style={{ ...styles.grid, gridTemplateColumns: `120px repeat(${sensors.length}, 48px)` }}>
        {/* Header row */}
        <div style={styles.headerCell}></div>
        {sensors.map(s => (
          <div key={s} style={styles.headerCell} title={s}>{abbrev(s)}</div>
        ))}

        {/* Data rows */}
        {machines.map(mid => {
          const st = statusMap[mid]
          const anomalyScore = st?.anomaly?.anomaly_score ?? 0
          const latestSensors = st?.latest_sensors || {}

          return (
            <React.Fragment key={mid}>
              <div style={styles.rowHeader}>{mid}</div>
              {sensors.map(sensor => {
                const health = Math.max(0, Math.min(100, Math.round(100 - anomalyScore * 100)))
                const rawVal = latestSensors[sensor]

                return (
                  <div
                    key={sensor}
                    style={{
                      ...styles.cell,
                      background: cellColor(health),
                    }}
                    title={rawVal != null ? `${sensor}: ${rawVal}` : ''}
                    onMouseEnter={() => setTooltip({ mid, sensor, rawVal, health })}
                    onMouseLeave={() => setTooltip(null)}
                  >
                    {health}%
                  </div>
                )
              })}
            </React.Fragment>
          )
        })}
      </div>
    </div>
  )
}
