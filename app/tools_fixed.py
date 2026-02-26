## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

from langchain_community.document_loaders import PyPDFLoader

## Simple PDF reader function that works
def read_pdf_content(file_path='data/sample.pdf'):
    """Read PDF and return actual content"""
    try:
        if not os.path.exists(file_path):
            return f"Error: PDF file not found at {file_path}"
        
        loader = PyPDFLoader(file_path=file_path)
        docs = loader.load()
        
        full_text = ""
        for page in docs:
            full_text += page.page_content + "\n\n"
        
        return full_text.strip()
    except Exception as e:
        return f"Error reading PDF: {str(e)}"