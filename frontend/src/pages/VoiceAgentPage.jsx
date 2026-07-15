import React, { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import '../App.css'

const API_URL = 'http://localhost:8000'
const WS_URL = 'ws://localhost:8000/ws'

function VoiceAgentPage() {
  const navigate = useNavigate()
  const [isConnected, setIsConnected] = useState(false)
  const [isRecording, setIsRecording] = useState(false)
  const [status, setStatus] = useState('Disconnected')
  const [conversation, setConversation] = useState([])
  const [currentTranscription, setCurrentTranscription] = useState('')
  const [streamingResponse, setStreamingResponse] = useState('')
  const [isStreaming, setIsStreaming] = useState(false)
  const [audioLevel, setAudioLevel] = useState(0)
  
  const wsRef = useRef(null)
  const mediaRecorderRef = useRef(null)
  const audioChunksRef = useRef([])
  const audioContextRef = useRef(null)
  const analyserRef = useRef(null)
  const animationFrameRef = useRef(null)
  const conversationEndRef = useRef(null)
  const audioPlayerRef = useRef(null)

  // Initialize WebSocket connection
  useEffect(() => {
    connectWebSocket()
    return () => {
      if (wsRef.current) {
        wsRef.current.close()
      }
      cleanupAudio()
    }
  }, [])

  // Auto-scroll to bottom when conversation updates
  useEffect(() => {
    if (conversationEndRef.current) {
      conversationEndRef.current.scrollTop = conversationEndRef.current.scrollHeight
    }
  }, [conversation, currentTranscription, streamingResponse])

  const connectWebSocket = () => {
    try {
      const ws = new WebSocket(WS_URL)
      wsRef.current = ws

      ws.onopen = () => {
        setIsConnected(true)
        setStatus('Connected')
      }

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          handleWebSocketMessage(data)
        } catch (e) {
          console.error('Error parsing WebSocket message:', e)
        }
      }

      ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        setStatus('Connection Error')
        setIsConnected(false)
      }

      ws.onclose = () => {
        setIsConnected(false)
        setStatus('Disconnected')
      }
    } catch (error) {
      console.error('Error connecting WebSocket:', error)
      setStatus('Connection Failed')
    }
  }

  const handleWebSocketMessage = (data) => {
    switch (data.type) {
      case 'connected':
        setStatus(data.message || 'Connected')
        break
      case 'transcription':
        setCurrentTranscription(data.text || '')
        // Add user message immediately when transcribed
        if (data.text) {
          setConversation(prev => {
            // Only add if this is a new transcription (not already in conversation)
            const lastMessage = prev[prev.length - 1]
            if (lastMessage?.role !== 'user' || lastMessage?.text !== data.text) {
              return [...prev, {
                role: 'user',
                text: data.text,
                timestamp: new Date()
              }]
            }
            return prev
          })
        }
        break
      case 'response_start':
        // User message should already be added from transcription
        // Just ensure it exists, but don't duplicate
        if (currentTranscription) {
          setConversation(prev => {
            const lastMessage = prev[prev.length - 1]
            // Only add if not already present
            if (lastMessage?.role !== 'user' || lastMessage?.text !== currentTranscription) {
              return [...prev, {
                role: 'user',
                text: currentTranscription,
                timestamp: new Date()
              }]
            }
            return prev
          })
        }
        setIsStreaming(true)
        break
      case 'response_chunk':
        setStreamingResponse(data.partial || '')
        setIsStreaming(true)
        break
      case 'response_complete':
        // Add agent response when complete (only once, replacing streaming version)
        const agentResponse = data.text || streamingResponse || ''
        setConversation(prev => {
          // Remove any temporary streaming messages
          let filtered = prev.filter(msg => !(msg.role === 'agent' && msg.isStreaming))
          
          // Also remove any duplicate agent messages with same text
          const seen = new Set()
          filtered = filtered.filter(msg => {
            if (msg.role === 'agent') {
              const key = msg.text
              if (seen.has(key)) {
                return false // Duplicate, remove it
              }
              seen.add(key)
            }
            return true
          })
          
          // Check if this exact agent response already exists
          const exists = filtered.some(msg => 
            msg.role === 'agent' && msg.text === agentResponse
          )
          
          if (exists) {
            // Already exists, don't add again
            return filtered
          }
          
          // Add final agent response
          return [...filtered, {
            role: 'agent',
            text: agentResponse,
            timestamp: new Date()
          }]
        })
        setCurrentTranscription('')
        setStreamingResponse('')
        setIsStreaming(false)
        
        // Play audio if provided
        if (data.audio_url || data.audio) {
          playAgentAudio(data.audio_url || data.audio)
        }
        break
      case 'status':
        setStatus(data.message || data.status || 'Processing')
        break
      case 'audio':
        // Play audio from agent
        if (data.audio) {
          playAgentAudio(data.audio, data.format || 'wav')
        }
        break
      case 'error':
        setStatus(`Error: ${data.message}`)
        break
      default:
        console.log('Unknown message type:', data.type)
    }
  }

  const cleanupAudio = () => {
    if (animationFrameRef.current) {
      cancelAnimationFrame(animationFrameRef.current)
    }
    if (audioContextRef.current) {
      audioContextRef.current.close()
    }
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop()
    }
  }

  const startAudioVisualization = (stream) => {
    audioContextRef.current = new (window.AudioContext || window.webkitAudioContext)()
    const source = audioContextRef.current.createMediaStreamSource(stream)
    analyserRef.current = audioContextRef.current.createAnalyser()
    analyserRef.current.fftSize = 256
    source.connect(analyserRef.current)

    const updateLevel = () => {
      if (!analyserRef.current) return
      const dataArray = new Uint8Array(analyserRef.current.frequencyBinCount)
      analyserRef.current.getByteFrequencyData(dataArray)
      const average = dataArray.reduce((a, b) => a + b) / dataArray.length
      setAudioLevel(average / 255)
      animationFrameRef.current = requestAnimationFrame(updateLevel)
    }
    updateLevel()
  }

  const toggleRecording = async () => {
    if (!isConnected) {
      alert('Please wait for connection...')
      return
    }

    if (isRecording) {
      // Stop recording
      if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
        mediaRecorderRef.current.stop()
      }
      setIsRecording(false)
      cleanupAudio()
    } else {
      // Start recording
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
        const mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' })
        mediaRecorderRef.current = mediaRecorder
        audioChunksRef.current = []

        startAudioVisualization(stream)

        mediaRecorder.ondataavailable = (event) => {
          if (event.data.size > 0) {
            audioChunksRef.current.push(event.data)
          }
        }

        mediaRecorder.onstop = () => {
          const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' })
          sendAudioToBackend(audioBlob)
          stream.getTracks().forEach(track => track.stop())
        }

        mediaRecorder.start(100) // Collect data every 100ms
        setIsRecording(true)
      } catch (error) {
        console.error('Error accessing microphone:', error)
        alert('Could not access microphone. Please check permissions.')
      }
    }
  }

  const sendAudioToBackend = (audioBlob) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      audioBlob.arrayBuffer().then(buffer => {
        wsRef.current.send(buffer)
      })
    }
  }

  const clearConversation = () => {
    setConversation([])
    setStreamingResponse('')
    setCurrentTranscription('')
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ command: 'clear_history' }))
    }
  }

  const playAgentAudio = async (audioData, format = 'wav') => {
    try {
      let audioBlob
      
      // If it's base64 encoded (from backend)
      if (typeof audioData === 'string' && audioData.startsWith('data:')) {
        // Data URL format
        const response = await fetch(audioData)
        audioBlob = await response.blob()
      } else if (typeof audioData === 'string' && !audioData.startsWith('http')) {
        // Base64 string
        const binaryString = atob(audioData)
        const bytes = new Uint8Array(binaryString.length)
        for (let i = 0; i < binaryString.length; i++) {
          bytes[i] = binaryString.charCodeAt(i)
        }
        const mimeType = format === 'wav' ? 'audio/wav' : 'audio/mpeg'
        audioBlob = new Blob([bytes], { type: mimeType })
      } else if (typeof audioData === 'string') {
        // URL - fetch it
        const response = await fetch(audioData)
        audioBlob = await response.blob()
      } else if (audioData instanceof Blob) {
        audioBlob = audioData
      } else {
        console.error('Unknown audio data format:', typeof audioData)
        return
      }
      
      const audioUrl = URL.createObjectURL(audioBlob)
      if (audioPlayerRef.current) {
        audioPlayerRef.current.src = audioUrl
        audioPlayerRef.current.play().catch(e => {
          console.error('Audio play error:', e)
          // Auto-cleanup on error
          URL.revokeObjectURL(audioUrl)
        })
        // Cleanup after playback
        audioPlayerRef.current.onended = () => {
          URL.revokeObjectURL(audioUrl)
        }
      }
    } catch (error) {
      console.error('Error playing audio:', error)
    }
  }

  const exportConversation = (format) => {
    if (format === 'json') {
      const jsonStr = JSON.stringify(conversation, null, 2)
      const blob = new Blob([jsonStr], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `conversation-${new Date().toISOString().split('T')[0]}.json`
      a.click()
      URL.revokeObjectURL(url)
    } else if (format === 'txt') {
      const txtContent = conversation.map(msg => 
        `${msg.role === 'user' ? 'You' : 'Agent'}: ${msg.text}`
      ).join('\n\n')
      const blob = new Blob([txtContent], { type: 'text/plain' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `conversation-${new Date().toISOString().split('T')[0]}.txt`
      a.click()
      URL.revokeObjectURL(url)
    }
  }

  return (
    <div className="app">
      <div className="container">
        <header className="header">
          <button className="back-button" onClick={() => navigate('/')}>← Back</button>
          <h1>🎤 Voice Agent</h1>
          <p className="subtitle">Your AI Voice Assistant</p>
        </header>

        <div className="status-bar">
          <div className={`status-indicator ${isConnected ? 'connected' : 'disconnected'}`}></div>
          <span className="status-text">{status}</span>
        </div>

        <div className="main-content">
          <div className="voice-control">
            <div className="record-button-wrapper">
              <button
                className={`record-button ${isRecording ? 'recording' : ''}`}
                onClick={toggleRecording}
                disabled={!isConnected}
                style={{
                  boxShadow: isRecording 
                    ? `0 0 ${20 + audioLevel * 30}px rgba(245, 87, 108, ${0.4 + audioLevel * 0.4})`
                    : undefined
                }}
              >
                {isRecording ? (
                  <>
                    <span className="pulse" style={{ transform: `scale(${1 + audioLevel})` }}></span>
                    <span>Stop</span>
                  </>
                ) : (
                  <>
                    <span className="mic-icon">🎤</span>
                    <span>Start Talking</span>
                  </>
                )}
              </button>
              {isRecording && (
                <div className="audio-visualizer">
                  {[...Array(20)].map((_, i) => (
                    <div
                      key={i}
                      className="audio-bar"
                      style={{
                        height: `${10 + audioLevel * 50 * (1 - Math.abs(i - 10) / 10)}px`,
                        animationDelay: `${i * 0.05}s`
                      }}
                    />
                  ))}
                </div>
              )}
            </div>
          </div>

          <div className="conversation-container">
            <div className="conversation-header">
              <h2>Conversation</h2>
              <div className="header-buttons">
                <button onClick={() => exportConversation('txt')} className="export-button" title="Export as Text">
                  💾 TXT
                </button>
                <button onClick={() => exportConversation('json')} className="export-button" title="Export as JSON">
                  💾 JSON
                </button>
                <button onClick={clearConversation} className="clear-button">
                  Clear
                </button>
              </div>
            </div>
            <div className="conversation-messages" ref={conversationEndRef} style={{ overflowY: 'auto', maxHeight: 'calc(90vh - 300px)' }}>
              {/* Hidden audio player for agent responses */}
              <audio ref={audioPlayerRef} style={{ display: 'none' }} />
              {conversation.map((msg, idx) => (
                <div key={idx} className={`message ${msg.role}`}>
                  <div className="message-header">
                    <span className="message-role">{msg.role === 'user' ? '👤 You' : '🤖 Agent'}</span>
                    <span className="message-time">
                      {msg.timestamp.toLocaleTimeString()}
                    </span>
                  </div>
                  <div className="message-content">{msg.text}</div>
                </div>
              ))}
              {/* Show current transcription if actively transcribing (not yet in conversation) */}
              {currentTranscription && !conversation.some(msg => msg.role === 'user' && msg.text === currentTranscription) && !isStreaming && (
                <div className="message user transcribing">
                  <div className="message-header">
                    <span className="message-role">👤 You</span>
                    <span className="message-time">(transcribing...)</span>
                  </div>
                  <div className="message-content">{currentTranscription}</div>
                </div>
              )}
              {/* Show streaming response (temporary, will be replaced by final message) */}
              {isStreaming && streamingResponse && (
                <div className="message agent streaming">
                  <div className="message-header">
                    <span className="message-role">🤖 Agent</span>
                    <span className="message-time">(typing...)</span>
                  </div>
                  <div className="message-content">{streamingResponse}</div>
                </div>
              )}
              {conversation.length === 0 && !currentTranscription && !isStreaming && (
                <div className="empty-state">
                  <p>Ready for next input</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default VoiceAgentPage


