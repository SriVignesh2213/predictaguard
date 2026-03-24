import React from 'react'
import { DomainProvider } from './context/DomainContext.jsx'
import Dashboard from './pages/Dashboard.jsx'

export default function App() {
  return (
    <DomainProvider>
      <Dashboard />
    </DomainProvider>
  )
}
