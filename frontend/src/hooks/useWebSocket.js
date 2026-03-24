import { useEffect, useRef, useState, useCallback } from 'react'

/**
 * WebSocket hook with exponential backoff auto-reconnect.
 * Connects to ws://localhost:8000/ws/live
 */
export default function useWebSocket() {
  const [messages, setMessages] = useState([])
  const [isConnected, setIsConnected] = useState(false)
  const wsRef = useRef(null)
  const retryRef = useRef(0)
  const timerRef = useRef(null)
  const maxMessages = 20

  const connect = useCallback(() => {
    try {
      const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
      const host = window.location.hostname || 'localhost'
      const ws = new WebSocket(`${protocol}://${host}:8000/ws/live`)

      ws.onopen = () => {
        setIsConnected(true)
        setMessages([]) // CLEAR OLD LOGS SO WE DON'T DISPLAY STALE ARRAYS BEFORE CRASH
        retryRef.current = 0
        // Send keep-alive pings
        timerRef.current = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) {
            ws.send('ping')
          }
        }, 5000)
      }

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          setMessages(prev => {
            const next = Array.isArray(data) ? [...data, ...prev] : [data, ...prev]
            return next.slice(0, maxMessages)
          })
        } catch {}
      }

      ws.onclose = () => {
        setIsConnected(false)
        clearInterval(timerRef.current)
        // Exponential backoff: 1s, 2s, 4s, 8s, 16s, max 30s
        const delay = Math.min(1000 * Math.pow(2, retryRef.current), 30000)
        retryRef.current += 1
        setTimeout(connect, delay)
      }

      ws.onerror = () => {
        ws.close()
      }

      wsRef.current = ws
    } catch {
      const delay = Math.min(1000 * Math.pow(2, retryRef.current), 30000)
      retryRef.current += 1
      setTimeout(connect, delay)
    }
  }, [])

  useEffect(() => {
    connect()
    return () => {
      clearInterval(timerRef.current)
      if (wsRef.current) {
        wsRef.current.close()
      }
    }
  }, [connect])

  return { messages, isConnected }
}
