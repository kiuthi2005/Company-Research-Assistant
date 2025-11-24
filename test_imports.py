"""
Test script to verify all imports work correctly
Run this before starting the Streamlit app: python test_imports.py
"""

print("Testing imports...")

try:
    print("1. Testing agent module...")
    from agent import CompanyResearchAgent, AgentState, ResearchSource, AccountPlan, AccountPlanSection
    print("   ✅ agent module imported successfully")
    print(f"   - CompanyResearchAgent: {CompanyResearchAgent}")
    print(f"   - AgentState: {AgentState}")
except ImportError as e:
    print(f"   ❌ Failed to import agent module: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

try:
    print("2. Testing research module...")
    from research import research_company, search_company_info
    print("   ✅ research module imported successfully")
except ImportError as e:
    print(f"   ❌ Failed to import research module: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

try:
    print("3. Testing OpenAI...")
    from openai import OpenAI
    print("   ✅ OpenAI imported successfully")
except ImportError as e:
    print(f"   ⚠️  OpenAI not available: {e}")
    print("   (This is okay if you'll enter API key in the app)")

try:
    print("4. Testing Streamlit...")
    import streamlit as st
    print("   ✅ Streamlit imported successfully")
except ImportError as e:
    print(f"   ❌ Failed to import Streamlit: {e}")
    exit(1)

try:
    print("5. Testing other dependencies...")
    import requests
    from bs4 import BeautifulSoup
    from docx import Document
    print("   ✅ All dependencies imported successfully")
except ImportError as e:
    print(f"   ❌ Missing dependency: {e}")
    print("   Run: pip install -r requirements.txt")
    exit(1)

print("\n✅ All imports successful! You can run: streamlit run app.py")

