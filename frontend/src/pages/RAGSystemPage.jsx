import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import './RAGSystemPage.css'

const API_URL = 'http://localhost:8000'

function RAGSystemPage() {
  const navigate = useNavigate()
  const [uploading, setUploading] = useState(false)
  const [uploadStatus, setUploadStatus] = useState(null)
  const [uploadedFiles, setUploadedFiles] = useState([])
  const [query, setQuery] = useState('')
  const [querying, setQuerying] = useState(false)
  const [results, setResults] = useState(null)
  const [ragAvailable, setRagAvailable] = useState(false)

  useEffect(() => {
    checkRAGStatus()
  }, [])

  const checkRAGStatus = async () => {
    try {
      const response = await fetch(`${API_URL}/rag/status`)
      const result = await response.json()
      setRagAvailable(result.available)
      if (result.available) {
        setUploadStatus({ type: 'info', message: '✅ RAG system ready' })
        setTimeout(() => setUploadStatus(null), 3000)
      }
    } catch (error) {
      setRagAvailable(false)
      setUploadStatus({ type: 'error', message: '❌ RAG system not available' })
    }
  }

  const handleFileUpload = async (event) => {
    const file = event.target.files[0]
    if (!file) return

    setUploading(true)
    setUploadStatus(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch(`${API_URL}/rag/upload`, {
        method: 'POST',
        body: formData
      })

      const result = await response.json()

      if (result.success) {
        setUploadStatus({
          type: 'success',
          message: `✅ ${result.message || 'File uploaded successfully!'}`
        })
        setUploadedFiles(prev => [...prev, {
          name: file.name,
          id: result.file_id,
          modality: result.modality,
          uploadedAt: new Date()
        }])
        setTimeout(() => setUploadStatus(null), 5000)
      } else {
        setUploadStatus({
          type: 'error',
          message: `❌ Upload failed: ${result.error || result.detail || 'Unknown error'}`
        })
      }
    } catch (error) {
      setUploadStatus({
        type: 'error',
        message: `❌ Error: ${error.message}`
      })
    } finally {
      setUploading(false)
      event.target.value = ''
    }
  }

  const handleQuery = async () => {
    if (!query.trim()) return

    setQuerying(true)
    setResults(null)

    try {
      const response = await fetch(`${API_URL}/rag/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ query: query })
      })

      const result = await response.json()

      if (result.error) {
        setResults({ error: result.error })
      } else {
        setResults(result)
      }
    } catch (error) {
      setResults({ error: error.message })
    } finally {
      setQuerying(false)
    }
  }

  return (
    <div className="rag-page">
      <div className="rag-container">
        <header className="rag-header">
          <button className="back-button" onClick={() => navigate('/')}>← Back</button>
          <h1>📚 RAG System</h1>
          <p className="subtitle">Upload documents and query your knowledge base</p>
        </header>

        {uploadStatus && (
          <div className={`status-banner ${uploadStatus.type}`}>
            {uploadStatus.message}
          </div>
        )}

        <div className="rag-content">
          <div className="upload-section">
            <h2>📄 Upload Documents</h2>
            <div className="upload-area">
              <input
                type="file"
                id="file-upload"
                onChange={handleFileUpload}
                disabled={uploading || !ragAvailable}
                accept=".pdf,.txt,.docx,.jpg,.jpeg,.png,.mp3,.wav,.mp4,.avi"
                style={{ display: 'none' }}
              />
              <label htmlFor="file-upload" className={`upload-button ${uploading ? 'uploading' : ''}`}>
                {uploading ? (
                  <>
                    <span className="upload-spinner">⏳</span>
                    <span>Uploading...</span>
                  </>
                ) : (
                  <>
                    <span>📄</span>
                    <span>Choose File</span>
                  </>
                )}
              </label>
              <p className="upload-hint">Supported: PDF, TXT, DOCX, Images, Audio, Video</p>
            </div>

            {uploadedFiles.length > 0 && (
              <div className="uploaded-files">
                <h3>Uploaded Files ({uploadedFiles.length})</h3>
                <div className="files-list">
                  {uploadedFiles.map((file, index) => (
                    <div key={index} className="file-item">
                      <span className="file-icon">
                        {file.modality === 'text' && '📄'}
                        {file.modality === 'image' && '🖼️'}
                        {file.modality === 'audio' && '🎵'}
                        {file.modality === 'video' && '🎬'}
                      </span>
                      <span className="file-name">{file.name}</span>
                      <span className="file-modality">{file.modality}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="query-section">
            <h2>🔍 Query Knowledge Base</h2>
            <div className="query-input-area">
              <textarea
                className="query-input"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Ask a question about your uploaded documents..."
                rows="4"
                disabled={querying || !ragAvailable}
              />
              <button
                className="query-button"
                onClick={handleQuery}
                disabled={querying || !query.trim() || !ragAvailable}
              >
                {querying ? 'Searching...' : 'Search'}
              </button>
            </div>

            {results && (
              <div className="results-section">
                <h3>Results</h3>
                {results.error ? (
                  <div className="error-result">
                    <p>❌ Error: {results.error}</p>
                  </div>
                ) : (
                  <div className="result-content">
                    <div className="answer-box">
                      <h4>Answer:</h4>
                      <p>{results.answer || 'No answer provided'}</p>
                    </div>
                    {results.sources && results.sources.length > 0 && (
                      <div className="sources-box">
                        <h4>Sources:</h4>
                        <ul>
                          {results.sources.map((source, idx) => (
                            <li key={idx}>
                              {typeof source === 'string' ? source : source.content || source.text || JSON.stringify(source)}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    {results.metadata && (
                      <div className="metadata-box">
                        <h4>Metadata:</h4>
                        <pre>{JSON.stringify(results.metadata, null, 2)}</pre>
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default RAGSystemPage








