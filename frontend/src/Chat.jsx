import React, { useState } from 'react'
import axios from 'axios'

const API_URL = 'http://localhost:8000'

function Chat({ documents, selectedDocument }) {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [sources, setSources] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!question.trim()) {
      setError('Please enter a question')
      return
    }

    if (documents.length === 0) {
      setError('Please upload a PDF document first')
      return
    }

    setLoading(true)
    setError('')
    setAnswer('')
    setSources([])

    try {
      const response = await axios.post(`${API_URL}/query`, {
        question: question.trim(),
        document_id: selectedDocument?.id || null
      })

      setAnswer(response.data.answer)
      setSources(response.data.sources)
    } catch (err) {
      console.error('Error:', err)
      if (err.response) {
        setError(`Error: ${err.response.data.detail || 'Failed to get answer'}`)
      } else if (err.request) {
        setError('Cannot connect to backend. Make sure the server is running at http://localhost:8000')
      } else {
        setError('An unexpected error occurred')
      }
    } finally {
      setLoading(false)
    }
  }

  const sampleQuestions = [
    {
      icon: '💡',
      text: 'What is the main topic of this document?',
      category: 'Overview'
    },
    {
      icon: '📊',
      text: 'Summarize the key points',
      category: 'Summary'
    },
    {
      icon: '🔍',
      text: 'What are the main conclusions?',
      category: 'Analysis'
    },
    {
      icon: '📈',
      text: 'Are there any statistics or numbers mentioned?',
      category: 'Data'
    }
  ]

  const handleSampleClick = (sample) => {
    setQuestion(sample.text)
    setError('')
  }

  return (
    <div className="chat-container">
      {!answer && !loading && documents.length > 0 && (
        <div className="welcome-section">
          <div className="welcome-icon">💬</div>
          <h2>Ask questions about your documents</h2>
          <p>Get instant AI-powered answers with source citations</p>
        </div>
      )}

      {!answer && !loading && documents.length > 0 && (
        <div className="samples">
          <h3>Sample Questions</h3>
          <div className="sample-grid">
            {sampleQuestions.map((sample, idx) => (
              <button
                key={idx}
                className="sample-card"
                onClick={() => handleSampleClick(sample)}
                disabled={loading}
              >
                <div className="sample-icon">{sample.icon}</div>
                <div className="sample-content">
                  <span className="sample-category">{sample.category}</span>
                  <span className="sample-text">{sample.text}</span>
                </div>
              </button>
            ))}
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit} className="query-form">
        <div className="input-wrapper">
          <textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder={documents.length === 0 
              ? "Upload a PDF first to start asking questions..." 
              : "Ask anything about your document..."
            }
            rows={3}
            disabled={loading || documents.length === 0}
          />
          <button type="submit" disabled={loading || !question.trim() || documents.length === 0}>
            {loading ? (
              <>
                <span className="spinner"></span>
                Searching...
              </>
            ) : (
              <>
                <span className="button-icon">🔍</span>
                Ask Question
              </>
            )}
          </button>
        </div>
      </form>

      {error && (
        <div className="error-card">
          <span className="error-icon">⚠️</span>
          <div className="error-content">
            <strong>Error</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      {loading && (
        <div className="loading-card">
          <div className="loading-spinner"></div>
          <p>Analyzing your documents...</p>
        </div>
      )}

      {answer && !loading && (
        <div className="answer-card">
          <div className="answer-header">
            <span className="answer-icon">✅</span>
            <h3>Answer</h3>
          </div>
          <div className="answer-content">
            {answer}
          </div>
        </div>
      )}

      {sources.length > 0 && !loading && (
        <div className="sources-card">
          <div className="sources-header">
            <span className="sources-icon">📚</span>
            <h3>Sources</h3>
          </div>
          <div className="sources-grid">
            {sources.map((source, idx) => (
              <div key={idx} className="source-item">
                <div className="source-page">
                  <span className="page-icon">📄</span>
                  <span className="page-number">{source.document_name} - Page {source.page}</span>
                </div>
                <div className="source-text">
                  {source.text}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default Chat