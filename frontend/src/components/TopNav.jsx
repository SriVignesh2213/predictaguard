import React from 'react'
import { useDomain } from '../context/DomainContext.jsx'

const styles = {
  nav: {
    height: '48px',
    background: '#0a0a0a',
    borderBottom: '1px solid #2a2a2a',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: '0 24px',
  },
  brand: {
    fontFamily: "'Barlow', sans-serif",
    fontWeight: 600,
    fontSize: '13px',
    letterSpacing: '0.2em',
    color: '#f0f0f0',
  },
  tabs: {
    display: 'flex',
    gap: '4px',
  },
  tab: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '11px',
    fontWeight: 500,
    letterSpacing: '0.06em',
    textTransform: 'uppercase',
    padding: '6px 14px',
    border: 'none',
    cursor: 'pointer',
    transition: 'all 0.15s',
  },
  tabActive: {
    background: '#1c1c1c',
    color: '#f0f0f0',
    border: '1px solid #3a3a3a',
    borderRadius: '2px',
  },
  tabInactive: {
    background: 'transparent',
    color: '#4a4a4a',
    border: '1px solid transparent',
  },
  right: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
  },
  select: {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '11px',
    background: '#141414',
    color: '#8a8a8a',
    border: '1px solid #2a2a2a',
    padding: '4px 8px',
    outline: 'none',
    cursor: 'pointer',
  },
  liveIndicator: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
  },
  liveDot: {
    width: '6px',
    height: '6px',
    borderRadius: '50%',
    background: '#22cc77',
    animation: 'pulse-dot 2s ease-in-out infinite',
  },
  liveText: {
    fontFamily: "'Barlow', sans-serif",
    fontSize: '10px',
    fontWeight: 600,
    letterSpacing: '0.1em',
    color: '#22cc77',
  },
}

export default function TopNav() {
  const { activeDomain, activeMachine, setDomain, setMachine, domainConfig, allDomains } = useDomain()

  const domainLabels = {
    screw: 'Screw Mfg',
    spinning: 'Spinning Mills',
    pharma: 'Pharma Pkg',
  }

  return (
    <nav style={styles.nav}>
      <div style={styles.brand}>PREDICTAGUARD</div>

      <div style={styles.tabs}>
        {Object.keys(allDomains).map(d => (
          <button
            key={d}
            onClick={() => setDomain(d)}
            style={{
              ...styles.tab,
              ...(d === activeDomain ? styles.tabActive : styles.tabInactive),
            }}
          >
            {domainLabels[d]}
          </button>
        ))}
      </div>

      <div style={styles.right}>
        <select
          style={styles.select}
          value={activeMachine}
          onChange={e => setMachine(e.target.value)}
        >
          {domainConfig.machines.map(m => (
            <option key={m} value={m}>{m}</option>
          ))}
        </select>

        <div style={styles.liveIndicator}>
          <div style={styles.liveDot} />
          <span style={styles.liveText}>LIVE</span>
        </div>
      </div>
    </nav>
  )
}
