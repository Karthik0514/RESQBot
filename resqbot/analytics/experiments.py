"""Repeatable seed-based scenario runner for reproducible experiments."""
from resqbot.simulation.world import RescueWorld
from resqbot.analytics.metrics import mission_snapshot
def run_seeded_trials(seeds=(11,23,37),max_steps=1200):
    rows=[]
    for seed in seeds:
        world=RescueWorld(seed=seed); world.running=True
        ticks=0
        for ticks in range(1,max_steps+1):
            if not world.running or world.complete: break
            world.multi_tick()
        rows.append({"seed":seed,"ticks_executed":ticks,**mission_snapshot(world)})
    return rows
