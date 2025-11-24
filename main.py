"""
Legacy main.py - This file has been replaced by the new modular architecture.

To run the application, use:
    streamlit run app.py

The new architecture includes:
- app.py: Main Streamlit application with conversational interface
- agent.py: Core agent logic with agentic behavior
- research.py: Research and web scraping module

See README.md for full documentation.
"""

# Redirect to new app
import subprocess
import sys

if __name__ == "__main__":
    print("This file has been replaced. Running app.py instead...")
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
