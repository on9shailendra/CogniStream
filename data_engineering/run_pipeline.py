
import subprocess
import sys
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Scripts to execute in sequence
SCRIPTS = [
    "extraction/generate_mock_data.py",
    "processing/clean_events.py",
    "processing/validate_events.py",
    "analytics/focus_session_analysis.py",
    "analytics/interruption_analysis.py",
    "analytics/context_switching_analysis.py"
]

def run_pipeline():
    print("\n========== COGNISTREAM PIPELINE STARTED ==========\n")

    for script in SCRIPTS:
        script_path = PROJECT_ROOT / "data_engineering" / script

        print(f"\nRunning: {script}")

        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=PROJECT_ROOT
        )

        if result.returncode != 0:
            print(f"\nPipeline failed at: {script}")
            sys.exit(result.returncode)

        print(f"Completed: {script}")

    print("\n========== PIPELINE COMPLETED SUCCESSFULLY ==========\n")


if __name__ == "__main__":
    run_pipeline()

