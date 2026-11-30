# V8 Upgrade Notes
V8 retains the V7 three-agent simulation, survivor detection and priority scheduling, risk-aware A*, hazard evolution, battery management, communication telemetry, fault recovery, logging and mission exports.

Added:
1. Command-centre dashboard with fleet status and mission metric cards.
2. Simulated 2D LiDAR using discrete ray casting.
3. Shared log-odds occupancy grid updated from robot range scans.
4. Mission analytics and additional JSON export metadata.
5. Seed-based experiment runner for repeatable scenarios.

Suggested experiments: compare map coverage over fixed simulation steps for multiple seeds; compare battery remaining with distance; report survivor detection rate, assisted rate, hazard events and coverage. Results describe only this synthetic simulation.
