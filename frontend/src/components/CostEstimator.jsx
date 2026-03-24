import React from 'react'
import { useDomain } from '../context/DomainContext.jsx'

const HOURLY_COSTS = {
  screw: 12000,
  spinning: 18000,
  pharma: 35000,
}

const styles = {
  wrapper: {
    background: '#141414',
    border: '1px solid #2a2a2a',
    padding: '20px 24px',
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
  cost: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '28px',
    fontWeight: 500,
    color: '#f0f0f0',
    lineHeight: 1.2,
    marginBottom: '6px',
  },
  sub: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '10px',
    color: '#4a4a4a',
    marginBottom: '8px',
    lineHeight: 1.5,
  },
  rate: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '10px',
    color: '#4a4a4a',
    marginTop: '8px',
  },
  badge: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '10px',
    fontWeight: 600,
    textTransform: 'uppercase',
    letterSpacing: '0.08em',
    padding: '2px 8px',
    borderRadius: '2px',
    display: 'inline-block',
    marginTop: '4px',
  },
}

function tierInfo(cost) {
  if (cost >= 500000) return { label: 'CRITICAL', color: '#ff4444' }
  if (cost >= 200000) return { label: 'HIGH', color: '#ff8800' }
  if (cost >= 50000)  return { label: 'MEDIUM', color: '#cccc00' }
  return { label: 'LOW', color: '#22cc77' }
}

function formatCurrency(val) {
  return '₹' + Math.round(val).toLocaleString('en-IN')
}

export default function CostEstimator({ status }) {
  const { activeDomain } = useDomain()

  const failureProb = status?.failure?.failure_prob ?? 0
  const rulHours = status?.failure?.rul_hours ?? 999
  const hourlyRate = HOURLY_COSTS[activeDomain] || 12000

  const estimatedCost = hourlyRate * failureProb * Math.min(rulHours, 999)
  const tier = tierInfo(estimatedCost)

  return (
    <div style={styles.wrapper}>
      <div style={styles.title}>Downtime Cost Estimate</div>
      <div style={styles.cost}>{formatCurrency(estimatedCost)}</div>
      <div style={styles.sub}>
        based on {(failureProb * 100).toFixed(1)}% failure × {rulHours >= 999 ? '999+' : rulHours.toFixed(1)}h remaining
      </div>
      <div style={{ ...styles.badge, color: tier.color, border: `1px solid ${tier.color}` }}>
        {tier.label}
      </div>
      <div style={styles.rate}>{formatCurrency(hourlyRate)}/hr downtime rate</div>
    </div>
  )
}
