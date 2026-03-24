import { useState, useEffect, useRef, useCallback } from 'react'
import axios from 'axios'
import { useDomain } from '../context/DomainContext.jsx'

const API = 'http://localhost:8000'

/**
 * Polling + state management hook for machine data.
 * Fetches readings, predictions, and status for the active machine.
 */
export default function useMachineData() {
  const { activeDomain, activeMachine, domainConfig } = useDomain()

  const [readings, setReadings] = useState([])
  const [status, setStatus] = useState(null)
  const [anomalyLog, setAnomalyLog] = useState([])
  const [repairQueue, setRepairQueue] = useState([])
  const [loading, setLoading] = useState(false)

  // Clear data on domain/machine switch
  const prevDomain = useRef(activeDomain)
  const prevMachine = useRef(activeMachine)

  useEffect(() => {
    if (prevDomain.current !== activeDomain || prevMachine.current !== activeMachine) {
      setReadings([])
      setStatus(null)
      setAnomalyLog([])
      prevDomain.current = activeDomain
      prevMachine.current = activeMachine
    }
  }, [activeDomain, activeMachine])

  // Fetch readings
  const fetchReadings = useCallback(async () => {
    try {
      const res = await axios.get(`${API}/sensors/readings/${activeMachine}?limit=100`)
      setReadings(res.data)
    } catch {}
  }, [activeMachine])

  // Fetch status (combined anomaly + failure + RUL)
  const fetchStatus = useCallback(async () => {
    try {
      const res = await axios.get(`${API}/predict/status/${activeMachine}?domain=${activeDomain}`)
      setStatus(res.data)
    } catch {}
  }, [activeMachine, activeDomain])

  // Fetch anomaly log for all machines in domain
  const fetchAnomalyLog = useCallback(async () => {
    try {
      const results = []
      for (const mid of domainConfig.machines) {
        const res = await axios.get(`${API}/predict/anomaly/${mid}`)
        if (res.data.is_anomaly || res.data.anomaly_score >= 0.5) {
          results.push(res.data)
        }
      }
      setAnomalyLog(prev => {
        const combined = [...results, ...prev]
        return combined.slice(0, 10)
      })
    } catch {}
  }, [domainConfig.machines])

  // Fetch repair queue
  const fetchRepairQueue = useCallback(async () => {
    try {
      const res = await axios.get(`${API}/maintenance/queue`)
      setRepairQueue(res.data)
    } catch {}
  }, [])

  // Complete a repair task
  const completeTask = useCallback(async (taskId) => {
    try {
      await axios.patch(`${API}/maintenance/complete/${taskId}`)
      fetchRepairQueue()
    } catch {}
  }, [fetchRepairQueue])

  // Fetch status for all machines (used by heatmap)
  const fetchAllStatus = useCallback(async () => {
    const statuses = {}
    for (const mid of domainConfig.machines) {
      try {
        const res = await axios.get(`${API}/predict/status/${mid}?domain=${activeDomain}`)
        statuses[mid] = res.data
      } catch {
        statuses[mid] = null
      }
    }
    return statuses
  }, [domainConfig.machines, activeDomain])

  // Polling intervals
  useEffect(() => {
    fetchReadings()
    fetchStatus()
    fetchRepairQueue()

    const readingTimer = setInterval(fetchReadings, 2000)
    const statusTimer = setInterval(fetchStatus, 3000)
    const anomalyTimer = setInterval(fetchAnomalyLog, 5000)
    const queueTimer = setInterval(fetchRepairQueue, 5000)

    return () => {
      clearInterval(readingTimer)
      clearInterval(statusTimer)
      clearInterval(anomalyTimer)
      clearInterval(queueTimer)
    }
  }, [fetchReadings, fetchStatus, fetchAnomalyLog, fetchRepairQueue])

  return {
    readings,
    status,
    anomalyLog,
    repairQueue,
    loading,
    completeTask,
    fetchAllStatus,
    fetchRepairQueue,
  }
}
