#!/usr/bin/env python3
"""
Quick launcher for the BitGet AI Trading Dashboard
"""

import subprocess
import sys
import os

def main():
    """Launch the Streamlit dashboard"""
    print("🚀 Launching BitGet AI Trading Dashboard...")
    
    # Change to the correct directory
    dashboard_path = os.path.join(os.path.dirname(__file__), 'web', 'dashboard.py')
    
    # Launch Streamlit
    try:
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', dashboard_path,
            '--server.port', '8501',
            '--server.address', '0.0.0.0',
            '--theme.base', 'dark'
        ])
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped")
    except Exception as e:
        print(f"❌ Error launching dashboard: {e}")

if __name__ == "__main__":
    main()