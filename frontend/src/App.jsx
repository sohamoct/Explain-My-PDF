import React, { useState, useEffect } from 'react'
import axios from 'axios'
import Chat from './Chat'
import DocumentManager from './DocumentManager'

const API_URL = 'http://localhost:8000'

function App() {
  const [documents, setDocuments] = useState([])
  const [selectedDocument, setSelectedDocument] = useState(null)

  const fetchDocuments = async () => {
    try {
      const response = await axios.get(`${API_URL}/documents`)
      setDocuments(response.data)
    } catch (error) {
      console.error('Error fetching documents:', error)
    }
  }

  useEffect(() => {
    fetchDocuments()
  }, [])

  return (
    <div className="app">
      <div className="background-gradient"></div>
      <div className="content-wrapper">
        <header className="header">
          <div className="logo-section">
            <div className="logo-icon">📚</div>
            <div className="header-text">
              <h1>Universal PDF Assistant</h1>
              <p>Upload any PDF and ask questions - powered by AI</p>
            </div>
          </div>
          <div className="stats">
            <div className="stat-item">
              <span className="stat-icon">📄</span>
              <span className="stat-text">{documents.length} Documents</span>
            </div>
            <div className="stat-item">
              <span className="stat-icon">⚡</span>
              <span className="stat-text">Gemini 2.0 Flash</span>
            </div>
          </div>
        </header>
        
        <main className="main">
          <DocumentManager 
            documents={documents}
            selectedDocument={selectedDocument}
            onSelectDocument={setSelectedDocument}
            onDocumentsChange={fetchDocuments}
          />
          
          <Chat 
            documents={documents}
            selectedDocument={selectedDocument}
          />
        </main>
        
        <footer className="footer">
          <p>Built with FastAPI • React • Google AI</p>
        </footer>
      </div>
    </div>
  )
}

export default App