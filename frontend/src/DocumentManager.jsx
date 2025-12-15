import React, { useState } from 'react'
import axios from 'axios'

const API_URL = 'http://localhost:8000'

function DocumentManager({ documents, selectedDocument, onSelectDocument, onDocumentsChange }) {
  const [uploading, setUploading] = useState(false)
  const [uploadError, setUploadError] = useState('')
  const [uploadSuccess, setUploadSuccess] = useState('')
  const [dragActive, setDragActive] = useState(false)

  const handleUpload = async (file) => {
    if (!file) return

    if (!file.name.endsWith('.pdf')) {
      setUploadError('Please upload a PDF file')
      return
    }

    setUploading(true)
    setUploadError('')
    setUploadSuccess('')

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await axios.post(`${API_URL}/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      setUploadSuccess(`${response.data.name} uploaded successfully! (${response.data.pages} pages)`)
      onDocumentsChange()
      
      setTimeout(() => setUploadSuccess(''), 5000)
    } catch (error) {
      console.error('Upload error:', error)
      setUploadError(error.response?.data?.detail || 'Failed to upload file')
    } finally {
      setUploading(false)
    }
  }

  const handleFileSelect = (e) => {
    const file = e.target.files[0]
    if (file) handleUpload(file)
  }

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleUpload(e.dataTransfer.files[0])
    }
  }

  const handleDelete = async (docId, docName) => {
    if (!confirm(`Delete "${docName}"?`)) return

    try {
      await axios.delete(`${API_URL}/documents/${docId}`)
      onDocumentsChange()
      if (selectedDocument?.id === docId) {
        onSelectDocument(null)
      }
    } catch (error) {
      console.error('Delete error:', error)
      alert('Failed to delete document')
    }
  }

  return (
    <div className="document-manager">
      <div className="upload-section">
        <h2>📤 Upload Document</h2>
        
        <div 
          className={`upload-dropzone ${dragActive ? 'active' : ''}`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          <input
            type="file"
            id="file-upload"
            accept=".pdf"
            onChange={handleFileSelect}
            disabled={uploading}
            style={{ display: 'none' }}
          />
          
          <label htmlFor="file-upload" className="upload-label">
            {uploading ? (
              <>
                <div className="upload-spinner"></div>
                <p>Uploading and processing...</p>
              </>
            ) : (
              <>
                <div className="upload-icon">📁</div>
                <p>Click to upload or drag and drop</p>
                <span>PDF files only</span>
              </>
            )}
          </label>
        </div>

        {uploadError && (
          <div className="upload-message error">
            ⚠️ {uploadError}
          </div>
        )}

        {uploadSuccess && (
          <div className="upload-message success">
            ✅ {uploadSuccess}
          </div>
        )}
      </div>

      {documents.length > 0 && (
        <div className="documents-list">
          <h2>📚 Your Documents ({documents.length})</h2>
          
          <div className="documents-grid">
            {documents.map((doc) => (
              <div 
                key={doc.id} 
                className={`document-card ${selectedDocument?.id === doc.id ? 'selected' : ''}`}
                onClick={() => onSelectDocument(doc)}
              >
                <div className="document-header">
                  <span className="document-icon">📄</span>
                  <button 
                    className="delete-btn"
                    onClick={(e) => {
                      e.stopPropagation()
                      handleDelete(doc.id, doc.name)
                    }}
                  >
                    🗑️
                  </button>
                </div>
                
                <div className="document-info">
                  <h3>{doc.name}</h3>
                  <div className="document-meta">
                    <span>📃 {doc.pages} pages</span>
                    <span>💾 {doc.size_kb} KB</span>
                  </div>
                  <div className="document-date">
                    Uploaded: {new Date(doc.upload_date).toLocaleDateString()}
                  </div>
                </div>

                {selectedDocument?.id === doc.id && (
                  <div className="selected-badge">
                    ✓ Selected
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="search-info">
            {selectedDocument ? (
              <p>🎯 Searching in: <strong>{selectedDocument.name}</strong></p>
            ) : (
              <p>🔍 Searching across <strong>all documents</strong></p>
            )}
          </div>
        </div>
      )}

      {documents.length === 0 && !uploading && (
        <div className="empty-state">
          <div className="empty-icon">📭</div>
          <h3>No documents yet</h3>
          <p>Upload a PDF to get started</p>
        </div>
      )}
    </div>
  )
}

export default DocumentManager