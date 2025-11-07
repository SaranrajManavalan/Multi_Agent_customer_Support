"""
Quick launcher for Streamlit dashboard.
Run this script to start the Streamlit app.
"""
import subprocess
import sys
import os

if __name__ == "__main__":
    # Get the directory of this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    streamlit_app = os.path.join(script_dir, "streamlit_app.py")
    
    # Run streamlit
    subprocess.run([sys.executable, "-m", "streamlit", "run", streamlit_app])

