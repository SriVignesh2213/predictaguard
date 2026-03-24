import React from 'react'
import { useDomain } from '../context/DomainContext.jsx'
import useMachineData from '../hooks/useMachineData.js'
import TopNav from '../components/TopNav.jsx'
import DomainSelector from '../components/DomainSelector.jsx'
import StatCards from '../components/StatCards.jsx'
import SensorChart from '../components/SensorChart.jsx'
import FailureGauge from '../components/FailureGauge.jsx'
import AnomalyLog from '../components/AnomalyLog.jsx'
import RepairQueue from '../components/RepairQueue.jsx'
import MachineDiagnostics from '../components/MachineDiagnostics.jsx'
import CostEstimator from '../components/CostEstimator.jsx'
import LiveFeed from '../components/LiveFeed.jsx'

const styles = {
  page: {
    background: '#0a0a0a',
    minHeight: '100vh',
    width: '100%',
  },
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(12, 1fr)',
    gap: '1px',
    padding: '0',
  },
  fullWidth: { gridColumn: '1 / -1' },
  col3: { gridColumn: 'span 3' },
  col4: { gridColumn: 'span 4' },
  col6: { gridColumn: 'span 6' },
  col8: { gridColumn: 'span 8' },
}

export default function Dashboard() {
  const { activeMachine, domainConfig } = useDomain()
  const {
    readings,
    status,
    anomalyLog,
    repairQueue,
    completeTask,
    fetchAllStatus,
  } = useMachineData()

  return (
    <div style={styles.page}>
      {/* Row 1: Top Nav */}
      <div style={styles.fullWidth}>
        <TopNav />
      </div>

      {/* Row 2: Domain Selector */}
      <div style={styles.fullWidth}>
        <DomainSelector />
      </div>

      {/* Content Grid */}
      <div style={styles.grid}>
        {/* Row 3: Stat Cards (full width) */}
        <div style={styles.fullWidth}>
          <StatCards status={status} readings={readings} />
        </div>

        {/* Row 4: Sensor Chart (8 cols) | Failure Gauge (4 cols) */}
        <div style={styles.col8}>
          <SensorChart readings={readings} />
        </div>
        <div style={styles.col4}>
          <FailureGauge status={status} />
        </div>

        {/* Row 5: Machine Diagnostics (6 cols) | Anomaly Log (6 cols) */}
        <div style={styles.col6}>
          <MachineDiagnostics status={status} />
        </div>
        <div style={styles.col6}>
          <AnomalyLog anomalyLog={anomalyLog} />
        </div>

        {/* Row 6: Repair Queue (6 cols) | Cost Estimator (3 cols) | Live Feed (3 cols) */}
        <div style={styles.col6}>
          <RepairQueue repairQueue={repairQueue} onComplete={completeTask} />
        </div>
        <div style={styles.col3}>
          <CostEstimator status={status} />
        </div>
        <div style={styles.col3}>
          <LiveFeed />
        </div>
      </div>
    </div>
  )
}
