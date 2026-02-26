# Setup and Installation Guide

This guide will help you set up and run the fixed Financial Document Analyzer.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- OpenAI API key
- (Optional) Serper API key for web search functionality

## Step-by-Step Setup

### 1. Verify Python Installation

```bash
python --version
# or
python3 --version
```

You should see Python 3.8 or higher.

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements_fixed.txt
```

This will install all required packages including:
- CrewAI framework
- FastAPI and Uvicorn
- LangChain and LangChain Community
- OpenAI SDK
- PDF processing libraries
- And all other dependencies

### 4. Get API Keys

#### OpenAI API Key (Required)
1. Go to https://platform.openai.com/
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key (you won't be able to see it again!)

#### Serper API Key (Optional - for web search)
1. Go to https://serper.dev/
2. Sign up for an account
3. Get your API key from the dashboard

### 5. Configure Environment Variables

```bash
# Copy the example file
cp .env.example .env

# Edit the .env file
# On Linux/Mac:
nano .env

# On Windows:
notepad .env
```

Add your API keys:
```
OPENAI_API_KEY=your_actual_openai_key_here
SERPER_API_KEY=your_actual_serper_key_here
```

### 6. Prepare Sample Document

Download a financial document:
```bash
# Create data directory if it doesn't exist
mkdir -p data

# Download Tesla's Q2 2025 financial update (example)
# Save it to data/sample.pdf or data/TSLA-Q2-2025-Update.pdf
```

Or use any financial PDF you have.

### 7. Run Tests

Before running the application, verify everything is set up correctly:

```bash
python test_fixed.py
```

This will test:
- All imports
- Environment variables
- File structure
- PDF reading capability
- Agent initialization
- Task initialization

### 8. Run the Application

```bash
python main_fixed.py
```

You should see output like:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 9. Test the API

#### Using Web Browser
1. Open http://localhost:8000/docs
2. This opens the interactive API documentation
3. Try the `/analyze` endpoint by uploading a PDF

#### Using curl
```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@data/TSLA-Q2-2025-Update.pdf" \
  -F "query=Analyze this financial document for investment insights"
```

#### Using Python
```python
import requests

url = "http://localhost:8000/analyze"
files = {"file": open("data/TSLA-Q2-2025-Update.pdf", "rb")}
data = {"query": "What are the key investment opportunities?"}

response = requests.post(url, files=files, data=data)
print(response.json())
```

## Troubleshooting

### Issue: ModuleNotFoundError

**Solution**: Make sure you've installed all dependencies
```bash
pip install -r requirements_fixed.txt
```

### Issue: API Key Error

**Solution**: Check your .env file
1. Verify OPENAI_API_KEY is set
2. Make sure there are no quotes around the key
3. Verify the key is valid on OpenAI platform

### Issue: PDF Reading Error

**Solution**: 
```bash
# Install PDF dependencies separately
pip install pypdf PyPDF2

# Or reinstall all dependencies
pip install -r requirements_fixed.txt --force-reinstall
```

### Issue: Port Already in Use

**Solution**: Change the port in main_fixed.py
```python
# Change from:
uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

# To:
uvicorn.run(app, host="0.0.0.0", port=8001, reload=True)
```

### Issue: File Upload Fails

**Solution**: Make sure data directory exists and has proper permissions
```bash
mkdir -p data
chmod 755 data
```

## Common Commands

```bash
# Activate virtual environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements_fixed.txt

# Run tests
python test_fixed.py

# Start the API server
python main_fixed.py

# Deactivate virtual environment
deactivate
```

## File Structure

After setup, your directory should look like:
```
financial-document-analyzer-debug/
├── venv/                          # Virtual environment (created)
├── data/                          # Financial documents (created)
│   └── TSLA-Q2-2025-Update.pdf   # Sample document
├── .env                           # Your API keys (created)
├── .env.example                   # Template for .env
├── main_fixed.py                  # Fixed main application
├── agents_fixed.py                # Fixed agent definitions
├── task_fixed.py                  # Fixed task definitions
├── tools_fixed.py                 # Fixed tools
├── requirements_fixed.txt         # Fixed dependencies
├── test_fixed.py                  # Test script
├── README_FIXED.md                # Complete documentation
├── BUGS_FIXED.md                  # Bug report
└── SETUP_GUIDE.md                 # This file
```

## Next Steps

1. ✅ Complete setup following this guide
2. ✅ Run tests to verify everything works
3. ✅ Test with sample financial document
4. 📖 Read BUGS_FIXED.md to understand what was fixed
5. 📖 Read README_FIXED.md for full documentation
6. 🚀 Start using the API for financial analysis

## Getting Help

If you encounter issues:
1. Check this setup guide
2. Review the troubleshooting section
3. Check BUGS_FIXED.md for known issues
4. Verify all dependencies are installed
5. Make sure API keys are correctly set

## Optional: Development Setup

For development purposes:

```bash
# Install development tools
pip install black pylint pytest

# Format code
black *.py

# Run linter
pylint main_fixed.py agents_fixed.py task_fixed.py tools_fixed.py

# Run with auto-reload (already enabled in main_fixed.py)
python main_fixed.py
```

## Security Notes

- Never commit your .env file to version control
- Keep your API keys secure
- Rotate API keys periodically
- Use environment variables for all sensitive data

## Performance Tips

1. **Use GPT-3.5-turbo for faster responses**: Edit agents_fixed.py
   ```python
   llm = ChatOpenAI(
       model="gpt-3.5-turbo",  # Faster and cheaper
       temperature=0.7,
       api_key=os.getenv("OPENAI_API_KEY")
   )
   ```

2. **Adjust max_iter for faster processing**: Lower values = faster but less thorough

3. **Use smaller PDFs for testing**: Large documents take longer to process

## Success Criteria

Your setup is complete when:
- ✅ All tests pass (test_fixed.py)
- ✅ API server starts without errors
- ✅ You can access http://localhost:8000/docs
- ✅ You can successfully analyze a financial document
- ✅ The response contains structured analysis

Congratulations! You're ready to use the Financial Document Analyzer! 🎉
