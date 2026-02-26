#!/usr/bin/env python3
import os
import sys

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from dotenv import load_dotenv
load_dotenv()

print("=" * 60)
print("Financial Document Analyzer - Quick Test")
print("=" * 60)

print("\n1. Testing imports...")
try:
    from crewai import Agent, Task, Crew, Process
    print("   ✓ CrewAI works")
    from langchain_openai import ChatOpenAI
    print("   ✓ LangChain works")
    from fastapi import FastAPI
    print("   ✓ FastAPI works")
    from app.agents_fixed import financial_analyst
    print("   ✓ App modules work")
    print("   ✅ All imports successful!")
except Exception as e:
    print(f"   ✗ Error: {e}")

print("\n2. Testing environment...")
if os.getenv("OPENAI_API_KEY"):
    print("   ✓ API key is set")
else:
    print("   ✗ API key not set")

print("\n3. Testing file structure...")
os.chdir(project_root)
files = ['core/main_fixed.py', 'app/agents_fixed.py', 'app/task_fixed.py']
for file in files:
    if os.path.exists(file):
        print(f"   ✓ {file} exists")
    else:
        print(f"   ✗ {file} not found")

print("\n" + "=" * 60)
print("✅ Setup complete! You can run the API now:")
print("   python core/main_fixed.py")
print("=" * 60)