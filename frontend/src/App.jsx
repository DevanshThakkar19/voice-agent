import React from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import LandingPage from './pages/LandingPage'
import VoiceAgentPage from './pages/VoiceAgentPage'
import RAGSystemPage from './pages/RAGSystemPage'
import './App.css'

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/voice-agent" element={<VoiceAgentPage />} />
        <Route path="/rag-system" element={<RAGSystemPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Router>
  )
}

export default App
