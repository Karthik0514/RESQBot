# RESQBOT V8 Architecture
- `core`: dimensions, theme and geometry.
- `simulation`: world generation, hazard dynamics and multi-agent orchestration.
- `ai`: risk-aware A* and survivor ranking.
- `robotics`: simulated 2D ray-cast LiDAR.
- `mapping`: log-odds occupancy estimate updated from range scans.
- `analytics`: mission metrics and seeded experiment runner.
- `ui`: Pygame dashboard and map visualization.
- `services`: logging and JSON/CSV export.

The simulation world remains the source of truth. The occupancy grid is a separate sensor-derived estimate; V8 does not yet use it to replace V7 navigation.
