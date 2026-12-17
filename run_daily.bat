
@echo off
cd /d "C:\Users\shail\OneDrive - Quantum University\Desktop\Cognistream\CogniStream\CogniStream"

call venv\Scripts\activate.bat

python data_engineering\run_pipeline.py

pause
