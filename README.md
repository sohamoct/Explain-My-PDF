# 📚 ExplainMyPDF

An AI-powered PDF question-answering application built with FastAPI, React, and Google's Gemini 2.5 Flash. Upload any PDF and ask questions about it - get instant, accurate answers with source citations, just like NotebookLM!

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![React](https://img.shields.io/badge/React-18+-61DAFB.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)
![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-4285F4.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ Features

- 📤 **Upload Any PDF** - Drag & drop or click to upload any PDF document
- 🤖 **AI-Powered Q&A** - Ask questions in natural language, get intelligent answers
- 📚 **Multiple Documents** - Upload and manage multiple PDFs simultaneously
- 🎯 **Smart Search** - Query specific documents or search across all uploaded files
- 📖 **Source Citations** - Every answer includes page numbers and text excerpts
- ⚡ **Lightning Fast** - Powered by Gemini 2.5 Flash for instant responses
- 🎨 **Modern UI** - Beautiful, responsive interface with dark mode
- 🔒 **Privacy Focused** - All processing happens on your server

## 🎯 Use Cases

Perfect for:
- 📑 Research papers and academic documents
- 📊 Financial reports and business documents
- 📜 Legal contracts and agreements
- 📖 Books and textbooks
- 📝 Technical documentation
- 🗂️ Meeting notes and reports

## 🎬 Demo

![ExplainMyPDF Demo](screenshots/demo.gif)

## 🏗️ Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   React     │─────▶│   FastAPI    │─────▶│   Gemini    │
│  Frontend   │◀─────│   Backend    │◀─────│ 2.5 Flash   │
└─────────────┘      └──────────────┘      └─────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │ Vector Store │
                     │  (NumPy)     │
                     └──────────────┘
```

**Technology Stack:**
- **Backend:** FastAPI, Python 3.10+, Google GenAI SDK
- **Frontend:** React 18, Vite, Axios
- **AI Model:** Gemini 2.5 Flash Preview
- **Embeddings:** text-embedding-004
- **Vector Search:** NumPy (cosine similarity)

## 📋 Prerequisites

Before you begin, ensure you have:

- **Python 3.10 or higher** - [Download](https://www.python.org/downloads/)
- **Node.js 16 or higher** - [Download](https://nodejs.org/)
- **Git** - [Download](https://git-scm.com/)
- **Google AI API Key** - [Get it here](https://aistudio.google.com/app/apikey)

## 🚀 Quick Start

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/explainmypdf.git
cd explainmypdf
```

### 2️⃣ Backend Setup

#### Install Dependencies
```bash
pip install fastapi uvicorn pypdf numpy google-genai pydantic python-dotenv
```

#### Configure API Key
Create a `.env` file in the project root:
```bash
GOOGLE_API_KEY=your-api-key-here
```

#### Start Backend Server
```bash
python -m uvicorn main:app --reload
```

Backend will run at: **http://localhost:8000**

### 3️⃣ Frontend Setup

#### Navigate to Frontend
```bash
cd frontend
```

#### Install Dependencies
```bash
npm install
```

#### Start Development Server
```bash
npm run dev
```

Frontend will run at: **http://localhost:5173**

## 🎮 Usage

### Upload a Document
1. Open **http://localhost:5173** in your browser
2. Drag and drop a PDF or click "Upload Document"
3. Wait for processing (usually 10-30 seconds)

### Ask Questions
1. Type your question in the text area
2. Click "Ask Question" or press Enter
3. Get AI-powered answers with source citations

### Manage Documents
- **Select Document:** Click on a document card to query only that document
- **Search All:** Deselect to search across all uploaded documents
- **Delete Document:** Click the 🗑️ icon to remove a document

### Example Questions
- "What is the main topic of this document?"
- "Summarize the key findings"
- "What methodology was used?"
- "Are there any conclusions or recommendations?"

## 🔧 Configuration

You can customize the following in `main.py`:

```python
CHUNK_SIZE = 1000        # Characters per text chunk
CHUNK_OVERLAP = 200      # Overlap between chunks
TOP_K = 3                # Number of relevant chunks to retrieve
```

## 📁 Project Structure

```
explainmypdf/
├── main.py                      # FastAPI backend
├── .env                         # Environment variables (API key)
├── uploads/                     # Uploaded PDFs (auto-created)
├── indexes/                     # Document embeddings (auto-created)
├── frontend/
│   ├── src/
│   │   ├── main.jsx            # React entry point
│   │   ├── App.jsx             # Main app component
│   │   ├── Chat.jsx            # Q&A interface
│   │   ├── DocumentManager.jsx # Upload & document management
│   │   └── index.css           # Styles
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

## 🔌 API Endpoints

### `POST /upload`
Upload a PDF document.

**Request:** `multipart/form-data` with file
**Response:**
```json
{
  "document_id": "document_abc123",
  "name": "research_paper.pdf",
  "pages": 25,
  "message": "Document uploaded and indexed successfully"
}
```

### `GET /documents`
List all uploaded documents.

**Response:**
```json
[
  {
    "id": "document_abc123",
    "name": "research_paper.pdf",
    "pages": 25,
    "upload_date": "2024-12-15T10:30:00",
    "size_kb": 1024
  }
]
```

### `POST /query`
Ask questions about documents.

**Request:**
```json
{
  "question": "What are the main findings?",
  "document_id": "document_abc123"  // Optional, null for all docs
}
```

**Response:**
```json
{
  "answer": "The main findings include...",
  "sources": [
    {
      "page": 5,
      "text": "Excerpt from the document...",
      "document_name": "research_paper.pdf"
    }
  ]
}
```

### `DELETE /documents/{doc_id}`
Delete a document.

**Response:**
```json
{
  "message": "Document deleted successfully",
  "document_id": "document_abc123"
}
```

### `GET /health`
Check server health.

**Response:**
```json
{
  "status": "healthy",
  "documents_loaded": 3,
  "api_key_configured": true
}
```

## 🐛 Troubleshooting

### Backend Issues

**Problem:** `GOOGLE_API_KEY not configured`

**Solution:**
```bash
# Make sure .env file exists with:
GOOGLE_API_KEY=your-api-key-here

# Or set environment variable:
export GOOGLE_API_KEY="your-api-key-here"  # Linux/Mac
$env:GOOGLE_API_KEY="your-api-key-here"    # Windows PowerShell
```

---

**Problem:** `API Key not found. Please pass a valid API key`

**Solution:**
- Generate a new API key at https://aistudio.google.com/app/apikey
- Make sure no spaces or quotes in `.env` file
- Check API key restrictions (should allow Generative Language API)

---

**Problem:** `Failed to load resource: 500 (Internal Server Error)`

**Solution:**
- Check backend console for detailed error
- Ensure PDF is not corrupted
- Try with a simpler PDF first

### Frontend Issues

**Problem:** Cannot connect to backend

**Solution:**
- Ensure backend is running at http://localhost:8000
- Check CORS settings in `main.py`
- Verify API_URL in frontend components

---

**Problem:** Page is blank

**Solution:**
- Open browser console (F12) to check errors
- Ensure all frontend files are updated
- Clear browser cache and hard refresh (Ctrl+Shift+R)

## 🔒 Security Best Practices

- ✅ Never commit `.env` file or API keys to Git
- ✅ Use environment variables for sensitive data
- ✅ Add `.gitignore` to exclude sensitive files
- ✅ Regenerate API keys if accidentally exposed
- ✅ Set API key restrictions in Google AI Studio
- ✅ Use HTTPS in production
- ✅ Implement rate limiting for production use

## 📊 Performance Notes

### Current Limitations
- Documents stored in memory (session-based)
- Recommended: 10-20 documents per session
- Embedding generation: ~2-5 seconds per MB
- Query response time: 2-4 seconds

### Production Recommendations
For production deployment:
- Use PostgreSQL with pgvector for persistent storage
- Add Redis for caching
- Implement user authentication
- Add document upload limits
- Use async processing for large files
- Deploy with Docker

## 🚀 Deployment

### Deploy with Docker

```dockerfile
# Backend Dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY main.py .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables for Production

```bash
GOOGLE_API_KEY=your-api-key
CORS_ORIGINS=https://yourdomain.com
MAX_UPLOAD_SIZE=10485760  # 10MB
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 for Python code
- Use ESLint for JavaScript/React code
- Write clear commit messages
- Add tests for new features
- Update documentation

## 📝 Changelog

### Version 2.0.0 (Current)
- ✨ Universal PDF support (any PDF document)
- 📤 Drag-and-drop file upload
- 📚 Multiple document management
- 🎯 Document-specific or cross-document search
- 🗑️ Document deletion
- 🎨 Redesigned UI with modern aesthetics

### Version 1.0.0
- 🚀 Initial release
- 📄 Single PDF support (India Budget 2024-25)
- 💬 Basic Q&A functionality
- 📖 Source citations

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google AI** for Gemini 2.5 Flash and embedding models
- **FastAPI** for the amazing Python web framework
- **React** team for the UI library
- **Anthropic Claude** for development assistance
- **NotebookLM** for inspiration

## 👨‍💻 Author

Created by **[Your Name]**

- GitHub: [@yourusername](https://github.com/yourusername)
- LinkedIn: [Your Profile](https://linkedin.com/in/yourprofile)
- Email: your.email@example.com

## 📞 Support

For issues and questions:
- 🐛 [Open an issue](https://github.com/YOUR_USERNAME/explainmypdf/issues)
- 💬 [Discussions](https://github.com/YOUR_USERNAME/explainmypdf/discussions)
- 📧 Email: your.email@example.com

## ⭐ Star History

If you find this project useful, please consider giving it a star! ⭐

---

**Made with ❤️ using FastAPI • React • Gemini 2.5 Flash**