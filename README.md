# RESQBOT V8 — Streamlit Mission Control
A laptop-only multi-robot disaster rescue simulation with a polished browser dashboard. The V8 robotics engine is retained; the Pygame presentation is replaced by Streamlit and Plotly.

## Features
- Three cooperating simulated rescue robots.
- Retains frontier exploration, survivor detection, synthetic triage priority, risk-aware A*, dynamic hazards, battery-aware recharge, communication telemetry and temporary fault recovery.
- Simulated 2D LiDAR, shared log-odds occupancy mapping, mission analytics and JSON/CSV export.
- Streamlit command centre with interactive map, fleet telemetry, charts, controls and downloadable reports.
- No physical hardware or cloud hosting required.

## Windows 11 / VS Code setup
Install Python 3.10+; open this folder in VS Code and run:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```
Open `http://localhost:8501` if the browser does not open automatically. Alternatively, double-click `run_streamlit.bat`.

## Controls
- Deploy / Pause: run or pause the simulation.
- Step / 10 ticks: advance manually.
- Generate new scenario / Reset same scenario.
- Toggle planned paths, LiDAR rays, occupancy grid and unknown cells.
- Download mission JSON and fleet CSV from the sidebar.

## Tests
`python -m unittest discover -s tests -v`

## Architecture
The robotics engine remains in `resqbot/` (simulation, AI, robotics, mapping, analytics and services). `streamlit_app.py` is the presentation layer only.

## Academic limitations
This is a simulation, not a validated physical rescue robot. Sensor observations, thermal detections, triage categories, hazards, communication, battery use and failures are synthetic. Triage categories are not medical assessments. “Assisted” means a simulated robot reached and marked a survivor grid cell; no physical rescue occurs.
