import React from 'react'
import { useNavigate } from 'react-router-dom'
import './LandingPage.css'

function LandingPage() {
  const navigate = useNavigate()

  return (
    <div className="landing-page">
      <div className="landing-container">
        <header className="landing-header">
          <h1>🚀 AI Assistant Platform</h1>
          <p className="subtitle">Choose your assistant</p>
        </header>

        <div className="options-grid">
          <div className="option-card" onClick={() => navigate('/voice-agent')}>
            <div className="card-icon">🎤</div>
            <h2>Voice Agent</h2>
            <p>Interact with AI through natural voice conversations</p>
            <ul className="feature-list">
              <li>Real-time voice interaction</li>
              <li>Streaming AI responses</li>
              <li>Conversation export</li>
              <li>Audio visualization</li>
            </ul>
            <button className="card-button">Open Voice Agent</button>
          </div>

          <div className="option-card" onClick={() => navigate('/rag-system')}>
            <div className="card-icon">📚</div>
            <h2>RAG System</h2>
            <p>Upload documents and query your knowledge base</p>
            <ul className="feature-list">
              <li>Multimodal document ingestion</li>
              <li>Knowledge graph (Neo4j)</li>
              <li>Vector search (Qdrant)</li>
              <li>Hybrid search capabilities</li>
            </ul>
            <button className="card-button">Open RAG System</button>
          </div>
        </div>

        <footer className="landing-footer">
          <p>Both systems run independently on the same backend</p>
        </footer>
      </div>
    </div>
  )
}

export default LandingPage








