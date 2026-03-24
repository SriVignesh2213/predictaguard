import React, { useMemo } from 'react'
import { Line } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
} from 'chart.js'
import { useDomain } from '../context/DomainContext.jsx'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip)

const SENSOR_COLORS = {
  0: { border: '#e0e0e0', width: 1.5 },   // temp
  1: { border: '#666666', width: 1 },       // vibration
  2: { border: '#999999', width: 1 },       // pressure
  3: { border: '#4a4a4a', width: 1 },       // rpm / speed
  4: { border: '#bbbbbb', width: 1 },       // current
  5: { border: '#555555', width: 1, dash: [5, 3] }, // 6th sensor (dashed)
}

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
  legend: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '12px',
    marginTop: '12px',
  },
  legendItem: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '10px',
    color: '#8a8a8a',
  },
  legendLine: {
    width: '16px',
    height: '2px',
  },
}

export default function SensorChart({ readings }) {
  const { domainConfig } = useDomain()
  const sensors = domainConfig.sensors
  const units = domainConfig.units

  const chartData = useMemo(() => {
    const last50 = (readings || []).slice(-50)
    const labels = last50.map((_, i) => i + 1)

    const datasets = sensors.map((name, idx) => {
      const cfg = SENSOR_COLORS[idx] || SENSOR_COLORS[0]
      return {
        label: name,
        data: last50.map(r => r.sensors?.[name] ?? null),
        borderColor: cfg.border,
        borderWidth: cfg.width,
        borderDash: cfg.dash || [],
        pointRadius: 0,
        fill: false,
        tension: 0.3,
      }
    })

    return { labels, datasets }
  }, [readings, sensors])

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    interaction: {
      mode: 'index',
      intersect: false,
    },
    scales: {
      x: {
        grid: { color: '#1a1a1a' },
        ticks: {
          color: '#4a4a4a',
          font: { family: "'JetBrains Mono', monospace", size: 10 },
        },
      },
      y: {
        grid: { color: '#1a1a1a' },
        ticks: {
          color: '#4a4a4a',
          font: { family: "'JetBrains Mono', monospace", size: 10 },
        },
      },
    },
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: '#1c1c1c',
        titleColor: '#f0f0f0',
        bodyColor: '#8a8a8a',
        borderColor: '#3a3a3a',
        borderWidth: 1,
        titleFont: { family: "'Barlow', sans-serif", size: 11 },
        bodyFont: { family: "'JetBrains Mono', monospace", size: 10 },
      },
    },
  }

  return (
    <div style={styles.wrapper}>
      <div style={styles.title}>Sensor Readings — Last 50</div>
      <div style={{ height: '280px' }}>
        <Line data={chartData} options={options} />
      </div>
      <div style={styles.legend}>
        {sensors.map((name, idx) => {
          const cfg = SENSOR_COLORS[idx] || SENSOR_COLORS[0]
          return (
            <div key={name} style={styles.legendItem}>
              <div style={{
                ...styles.legendLine,
                background: cfg.border,
                borderTop: cfg.dash ? `2px dashed ${cfg.border}` : 'none',
                background: cfg.dash ? 'transparent' : cfg.border,
              }} />
              <span>{name} ({units[idx]})</span>
            </div>
          )
        })}
      </div>
    </div>
  )
}
