# Financial Document Analyzer 🚀

> AI-powered financial document analysis system with queue processing and database storage

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.3-green.svg)](https://fastapi.tiangolo.com/)
[![Groq](https://img.shields.io/badge/AI-Groq%20Llama%203.3-orange.svg)](https://groq.com/)

**VWO AI Internship Assignment - Complete Solution**

---

## 🎯 Project Overview

A production-ready financial document analysis system that processes PDFs using AI agents. Successfully debugged, enhanced, and deployed with FastAPI, CrewAI, and Groq AI.

### ✅ Core Features
- 📄 **PDF Processing** - Upload and analyze financial documents
- 🤖 **AI Analysis** - Powered by Groq's Llama 3.3 70B (free tier)
- 🌐 **REST API** - FastAPI with automatic documentation
- 📚 **Interactive Docs** - Swagger UI at `/docs`
- ✨ **Real Content Reading** - Actually reads and analyzes PDF content

### 🌟 Bonus Features Implemented
- 🔄 **Async Processing** - Celery + Redis for concurrent requests
- 💾 **Database Storage** - PostgreSQL for persistent history
- 🔐 **Authentication** - API key-based access control
- 📊 **Monitoring** - Flower dashboard for queue management
- 🐳 **Containerization** - Complete Docker deployment
- 📦 **Batch Processing** - Analyze multiple documents at once

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Groq API key ([Get free key](https://console.groq.com))
- Docker Desktop (optional, for bonus features)

### Basic Setup (5 minutes)

```bash
# 1. Clone the repository
git clone https://github.com/YOUR-USERNAME/financial-document-analyzer.git
cd financial-document-analyzer

# 2. Create virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements_fixed.txt

# 4. Setup environment
cp .env.example .env
# Edit .env and add: GROQ_API_KEY=your_key_here

# 5. Run the API
python core/main_fixed.py

# 6. Open browser
# Visit: http://localhost:8000/docs
```

### With Bonus Features (Using Docker)

```bash
# 1. Install bonus dependencies
pip install -r requirements_bonus.txt

# 2. Start all services
docker-compose up -d

# 3. Initialize database
python bonus/setup_bonus.py

# 4. Access services
# API Docs:  http://localhost:8000/docs
# Monitoring: http://localhost:5555
```

---

## 📁 Project Structure

```
financial-document-analyzer/
│
├── 📱 app/                         # Core application modules
│   ├── __init__.py                 # Module initialization
│   ├── agents_fixed.py             # AI agents (Financial Analyst, etc.)
│   ├── task_fixed.py               # Task definitions
│   └── tools_fixed.py              # PDF processing tools
│
├── 🎯 core/                        # Main entry point
│   └── main_fixed.py               # FastAPI application
│
├── 🌟 bonus/                       # Bonus features
│   ├── main_with_bonus.py          # Enhanced API
│   ├── celery_config.py            # Queue configuration
│   ├── celery_tasks.py             # Async tasks
│   ├── database.py                 # PostgreSQL models
│   └── setup_bonus.py              # Setup script
│
├── 🧪 test/                        # Testing
│   └── test_fixed.py               # Test suite
│
├── 📚 docs/                        # Documentation
│   ├── BUGS_FIXED.md               # All bugs and solutions
│   ├── SETUP_GUIDE.md              # Installation guide
│   ├── BONUS_FEATURES.md           # Bonus documentation
│   └── ASSIGNMENT_SUMMARY.md       # Executive summary
│
├── 📊 data/                        # Upload directory
├── 🐳 Docker files
│   ├── Dockerfile
│   └── docker-compose.yml
│
└── ⚙️ Configuration
    ├── .env.example
    ├── .gitignore
    ├── requirements_fixed.txt      # Core dependencies
    └── requirements_bonus.txt      # Full dependencies
```

---

## 🐛 Debugging Journey

### Issues Found & Fixed

1. **Import Path Errors** ❌ → ✅ Fixed modular imports
2. **Paid OpenAI API** ❌ → ✅ Switched to free Groq
3. **Tool Compatibility** ❌ → ✅ Updated for CrewAI
4. **Generic Responses** ❌ → ✅ Now reads actual PDF content
5. **Missing Dependencies** ❌ → ✅ Added all required packages

### Key Changes Made

```python
# Before: Undefined LLM
llm = llm  # ❌ Error

# After: Proper Groq configuration
llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)  # ✅ Works
```

**See [BUGS_FIXED.md](docs/BUGS_FIXED.md) for complete details**

---

## 📡 API Documentation

### Endpoints

#### `GET /` - Health Check
```bash
curl http://localhost:8000/
```

**Response:**
```json
{
  "message": "Financial Document Analyzer API is running"
}
```

#### `POST /analyze` - Analyze Document

**Request:**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@document.pdf" \
  -F "query=What are the key findings?"
```

**Response:**
```json
{
  "status": "success",
  "query": "What are the key findings?",
  "analysis": "Based on the document content...",
  "file_processed": "document.pdf"
}
```

### Bonus API Endpoints

With Docker running:

- `GET /status/{task_id}` - Check async task status
- `GET /history` - View analysis history
- `GET /result/{task_id}` - Get analysis result
- `POST /batch` - Batch document processing

**Full documentation**: http://localhost:8000/docs

---

## 🧪 Testing

### Run Test Suite

```bash
python test/test_fixed.py
```

**Expected Output:**
```
============================================================
Financial Document Analyzer - Quick Test
============================================================
1. Testing imports...
   ✓ CrewAI works
   ✓ LangChain works
   ✓ FastAPI works
   ✓ App modules work
   ✅ All imports successful!

2. Testing environment...
   ✓ API key is set

3. Testing file structure...
   ✓ core/main_fixed.py exists
   ✓ app/agents_fixed.py exists
   ✓ app/task_fixed.py exists

============================================================
✅ Setup complete! You can run the API now:
   python core/main_fixed.py
============================================================
```

### Manual API Testing

Visit http://localhost:8000/docs and:
1. Click on `POST /analyze`
2. Click "Try it out"
3. Upload any PDF
4. Type your question
5. Click "Execute"

---

## 🌟 Bonus Features Deep Dive

### 1. Queue Worker Model (Celery + Redis)

**Why?**
- Handle unlimited concurrent requests
- No HTTP timeouts
- Scalable architecture

**Tech Stack:**
- Celery for task distribution
- Redis as message broker
- Flower for monitoring

**Usage:**
```bash
# Start workers
docker-compose up -d

# Submit async task
curl -X POST "http://localhost:8000/analyze" \
  -H "X-API-Key: your-key" \
  -F "file=@doc.pdf" \
  -F "async_processing=true"

# Check status
curl "http://localhost:8000/status/{task_id}" \
  -H "X-API-Key: your-key"
```

### 2. Database Integration (PostgreSQL)

**Features:**
- User management
- Analysis history
- API key authentication
- Usage analytics

**Schema:**
```sql
users → documents → analyses → api_usage
```

**Query History:**
```bash
curl "http://localhost:8000/history?limit=10" \
  -H "X-API-Key: your-key"
```

**See [BONUS_FEATURES.md](docs/BONUS_FEATURES.md) for complete guide**

---

## 🐳 Docker Deployment

### Services

| Service | Port | Purpose |
|---------|------|---------|
| API | 8000 | REST API |
| PostgreSQL | 5432 | Database |
| Redis | 6379 | Message Queue |
| Flower | 5555 | Monitoring |
| Celery Workers | - | Task Processing |

### Commands

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Scale workers
docker-compose up -d --scale celery_worker=3

# Restart a service
docker-compose restart api
```

---

## 🔧 Configuration

### Environment Variables

Create `.env` file:

```bash
# Required for basic features
GROQ_API_KEY=gsk_your_groq_api_key_here

# Optional for bonus features
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/financial_analyzer
REDIS_URL=redis://localhost:6379/0
```

### Available Groq Models

- `llama-3.3-70b-versatile` (recommended) - Best overall
- `llama-3.1-70b-versatile` - Also excellent
- `mixtral-8x7b-32768` - Very fast
- `gemma2-9b-it` - Lightweight

---

## 🎓 Technologies Used

### Core Stack
- **FastAPI** - Modern, fast web framework
- **CrewAI** - AI agent orchestration
- **Groq** - Fast LLM inference (free tier)
- **LangChain** - LLM application framework
- **PyPDF** - PDF processing

### Bonus Stack
- **PostgreSQL** - Relational database
- **SQLAlchemy** - ORM
- **Redis** - In-memory data store
- **Celery** - Distributed task queue
- **Flower** - Celery monitoring
- **Docker** - Containerization

---

## 📚 Documentation

Complete documentation in `/docs`:

1. **[BUGS_FIXED.md](docs/BUGS_FIXED.md)** - All bugs and how they were fixed
2. **[SETUP_GUIDE.md](docs/SETUP_GUIDE.md)** - Detailed installation guide
3. **[BONUS_FEATURES.md](docs/BONUS_FEATURES.md)** - Bonus implementation details
4. **[ASSIGNMENT_SUMMARY.md](docs/ASSIGNMENT_SUMMARY.md)** - Executive summary

---

## 🎯 Assignment Completion

### ✅ Core Requirements
- [x] Fixed all import errors
- [x] Configured working environment
- [x] API running successfully
- [x] PDF processing working
- [x] AI analysis functional
- [x] Comprehensive documentation

### 🌟 Bonus Requirements
- [x] Queue Worker Model (Celery + Redis)
- [x] Database Integration (PostgreSQL)
- [x] Docker containerization
- [x] API authentication
- [x] Task monitoring
- [x] Batch processing

**Status**: ✅ **COMPLETE**

---

## 🚦 Performance

### Basic API
- **Response Time**: < 1s (health check)
- **Analysis Time**: 10-30s (depends on document size)
- **Concurrent Requests**: 1 (synchronous)

### With Bonus Features
- **Response Time**: < 1s (immediate task submission)
- **Processing**: Background (non-blocking)
- **Concurrent Requests**: Unlimited (queue-based)
- **Scalability**: Horizontal (add workers)

---

## 🔒 Security

- API key authentication
- Environment variable configuration
- No hardcoded credentials
- Input validation
- File type verification
- Automatic cleanup of uploaded files

---

## 🤝 Contributing

This is an assignment submission, but the code is structured for easy extension:

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📄 License

This project is for educational purposes as part of the VWO AI Internship Assignment.

---

## 👤 Author

**MUHAMMED Shihad**

- Position: Intern - Generative AI
- Assignment: Financial Document Analyzer Debug Challenge
- Status: ✅ Complete

---

## 🙏 Acknowledgments

- **VWO** - For the challenging and educational assignment
- **Groq** - For providing free, fast LLM API
- **CrewAI** - For the excellent AI agent framework
- **FastAPI** - For the modern web framework

---

## 📞 Support

For questions or issues:
- Check the [documentation](docs/)
- Review [SETUP_GUIDE.md](docs/SETUP_GUIDE.md)
- See [BUGS_FIXED.md](docs/BUGS_FIXED.md)

---

**🎉 Ready to analyze financial documents with AI!**

```bash
python core/main_fixed.py
# Visit: http://localhost:8000/docs
```
