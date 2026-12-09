# MPLADS AI Monitor — Streamlit prototype

## Run on Windows (VS Code)
1. Extract this ZIP.
2. Open the `MPLADS_AI_Monitor` folder in VS Code.
3. Open Terminal and run:
   `py -m venv .venv`
4. Activate:
   PowerShell: `.venv\Scripts\Activate.ps1`
   CMD: `.venv\Scripts\activate.bat`
5. Install:
   `py -m pip install -r requirements.txt`
6. Start:
   `py -m streamlit run app.py`

If `py` is unavailable, use `python` instead.

## Important data note
`data/MPLADS_Dashboard_Data.csv` contains illustrative DEMO rows only. It is not live government data.
Replace it with a verified export/API dataset before presenting numerical results as official.

## Images
Upload current official CM/minister portraits and Vidhana Soudha/infrastructure photos in the Overview page.
This prevents outdated or misidentified portraits from being embedded.

## Features
Overview, project explorer, financial analysis, rule-based AI screening indicators, CSV upload and download.
This is a student prototype, not an official government service.
