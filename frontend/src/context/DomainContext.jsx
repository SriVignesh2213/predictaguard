import React, { createContext, useContext, useState, useEffect } from 'react'

const DOMAIN_CONFIG = {
  screw: {
    label: 'Screw Mfg',
    machines: ['BOLT_PRESS_01', 'THREAD_ROLLER_02', 'HEADING_MACHINE_03'],
    sensors: ['spindle_temp', 'feed_vibration', 'hydraulic_pressure', 'spindle_rpm', 'drive_current', 'die_wear_index'],
    units: ['°C', 'mm/s', 'bar', 'rpm', 'A', 'idx'],
    hourlyCost: 12000,
    currency: '₹',
  },
  spinning: {
    label: 'Spinning Mills',
    machines: ['RING_FRAME_01', 'DRAW_FRAME_02', 'ROVING_MACHINE_03'],
    sensors: ['bearing_temp', 'spindle_vibration', 'yarn_tension', 'traveller_speed', 'motor_current', 'end_breakage_rate'],
    units: ['°C', 'mm/s', 'cN', 'rpm', 'A', 'breaks/hr'],
    hourlyCost: 18000,
    currency: '₹',
  },
  pharma: {
    label: 'Pharma Pkg',
    machines: ['BLISTER_PACK_01', 'CARTONER_02', 'LABELLER_03'],
    sensors: ['sealing_temp', 'conveyor_vibration', 'fill_pressure', 'pack_speed', 'servo_current', 'reject_rate'],
    units: ['°C', 'mm/s', 'bar', 'packs/min', 'A', '%'],
    hourlyCost: 35000,
    currency: '₹',
  },
}

const DomainContext = createContext(null)

export function DomainProvider({ children }) {
  const [activeDomain, setActiveDomain] = useState(() => {
    try { return localStorage.getItem('pg_domain') || 'screw' } catch { return 'screw' }
  })
  const [activeMachine, setActiveMachine] = useState(() => {
    try { return localStorage.getItem('pg_machine') || DOMAIN_CONFIG.screw.machines[0] } catch { return DOMAIN_CONFIG.screw.machines[0] }
  })

  const setDomain = (d) => {
    setActiveDomain(d)
    const firstMachine = DOMAIN_CONFIG[d].machines[0]
    setActiveMachine(firstMachine)
    try {
      localStorage.setItem('pg_domain', d)
      localStorage.setItem('pg_machine', firstMachine)
    } catch {}
  }

  const setMachine = (m) => {
    setActiveMachine(m)
    try { localStorage.setItem('pg_machine', m) } catch {}
  }

  // Validate stored machine belongs to stored domain
  useEffect(() => {
    const cfg = DOMAIN_CONFIG[activeDomain]
    if (cfg && !cfg.machines.includes(activeMachine)) {
      setActiveMachine(cfg.machines[0])
    }
  }, [activeDomain])

  const domainConfig = DOMAIN_CONFIG[activeDomain] || DOMAIN_CONFIG.screw

  return (
    <DomainContext.Provider value={{
      activeDomain,
      activeMachine,
      setDomain,
      setMachine,
      domainConfig,
      allDomains: DOMAIN_CONFIG,
    }}>
      {children}
    </DomainContext.Provider>
  )
}

export function useDomain() {
  const ctx = useContext(DomainContext)
  if (!ctx) throw new Error('useDomain must be used within DomainProvider')
  return ctx
}

export { DOMAIN_CONFIG }
export default DomainContext
