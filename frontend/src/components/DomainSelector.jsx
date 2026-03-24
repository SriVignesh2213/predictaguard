import React from 'react'
import { useDomain } from '../context/DomainContext.jsx'

const styles = {
  wrapper: {
    display: 'flex',
    alignItems: 'center',
    gap: '2px',
    padding: '8px 24px',
    background: '#0a0a0a',
    borderBottom: '1px solid #1f1f1f',
  },
  label: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '10px',
    fontWeight: 600,
    textTransform: 'uppercase',
    letterSpacing: '0.12em',
    color: '#4a4a4a',
    marginRight: '12px',
  },
  pill: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '10px',
    fontWeight: 500,
    textTransform: 'uppercase',
    letterSpacing: '0.08em',
    padding: '4px 12px',
    border: 'none',
    cursor: 'pointer',
    transition: 'all 0.15s',
    borderRadius: '2px',
  },
  active: {
    background: '#1c1c1c',
    color: '#f0f0f0',
    border: '1px solid #3a3a3a',
  },
  inactive: {
    background: 'transparent',
    color: '#4a4a4a',
    border: '1px solid transparent',
  },
}

export default function DomainSelector() {
  const { activeDomain, setDomain, allDomains } = useDomain()

  const labels = {
    screw: 'SCREW MANUFACTURING',
    spinning: 'SPINNING MILLS',
    pharma: 'PHARMACEUTICAL PACKAGING',
  }

  return (
    <div style={styles.wrapper}>
      <span style={styles.label}>Domain</span>
      {Object.keys(allDomains).map(d => (
        <button
          key={d}
          style={{
            ...styles.pill,
            ...(d === activeDomain ? styles.active : styles.inactive),
          }}
          onClick={() => setDomain(d)}
        >
          {labels[d]}
        </button>
      ))}
    </div>
  )
}
