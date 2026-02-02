#!/usr/bin/env python3

import subprocess
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def run_command(description, command):
    print(f"\n{'='*50}")
    print(f"{description}")
    print(f"{'='*50}")
    result = subprocess.run(command, shell=True)
    if result.returncode != 0:
        print(f"Warning: {description} had issues (exit code {result.returncode})")
    return result.returncode

def main():
    print("\n" + "="*50)
    print("  TradingFlow Pipeline")
    print("="*50)
    
    run_command(
        "Step 1: Initializing database tables...",
        f"{sys.executable} -m src.load.init_db"
    )
    
    run_command(
        "Step 2: Running ETL pipeline...",
        f"{sys.executable} -m src.etl_pipeline"
    )
    
    print("\n" + "="*50)
    print("  Pipeline Complete!")
    print("="*50)
    print("\nTo start the dashboard, run:")
    print("  streamlit run dashboard/app.py")
    print("\nThen open http://localhost:8501 in your browser.")

if __name__ == "__main__":
    main()

