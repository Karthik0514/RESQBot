# RESQBOT V8 — Advanced Autonomous Rescue Robotics Dashboard
A laptop-only 2D disaster-response robotics simulation built with Python and Pygame. V8 preserves V7's multi-robot rescue simulation and adds a redesigned command dashboard, simulated 2D LiDAR, log-odds occupancy mapping and mission analytics.

## Features
- Three cooperating rescue robots with shared knowledge.
- Risk-aware A* navigation, survivor target ranking and frontier exploration.
- Synthetic thermal survivor detection and illustrative triage categories.
- Battery-aware return/recharge, communication telemetry and temporary fault recovery.
- Simulated 2D LiDAR ray casting and shared log-odds occupancy grid.
- Fleet status cards, battery telemetry, map coverage, hazard and mission metrics.
- JSON/CSV mission export and seed-based repeatable trial runner.

## Windows 11 / VS Code setup
Install Python 3.10+ and open the extracted folder in VS Code:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```
Or double-click `run_windows.bat`.

## Controls
| Key | Action |
|---|---|
| SPACE | Start / pause |
| N | New disaster map |
| R | Reset |
| O | Add rubble |
| E | Export JSON/CSV |
| L | Toggle LiDAR rays |
| P | Toggle planned routes |
| M | Toggle occupancy layer |
| ESC | Quit |

## Tests
`python -m unittest discover -s tests -v`

## Structure
`resqbot/ai`, `analytics`, `core`, `mapping`, `robotics`, `services`, `simulation`, `ui`; plus `config`, `docs`, `experiments`, `results`, and `tests`.

## Academic limitations
This is an academic simulation, not a validated physical rescue robot. Maps, LiDAR, thermal detections, triage labels, hazards, communication, battery consumption and failures are synthetic. Triage labels are not medical assessments. “Assisted” means a simulated robot reached and marked a survivor grid cell; no physical rescue occurs. The LiDAR and occupancy grid are simplified educational models.
