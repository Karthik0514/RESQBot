import unittest
from resqbot.robotics.lidar import cast_scan
from resqbot.mapping.occupancy_grid import OccupancyGrid
from resqbot.simulation.world import RescueWorld
from resqbot.analytics.metrics import mission_snapshot
class V8Tests(unittest.TestCase):
    def test_lidar(self):
        scan=cast_scan((2,2),{(4,2)},10,10,max_range=5,rays=8)
        self.assertEqual(len(scan),8)
        self.assertTrue(any(hit for _,hit in scan))
    def test_occupancy(self):
        grid=OccupancyGrid(8,8)
        grid.update_scan([([(2,2),(3,2),(4,2)],True)])
        self.assertEqual(grid.state(2,2),grid.FREE)
        self.assertEqual(grid.state(4,2),grid.OCCUPIED)
    def test_world_sensor_scans(self):
        world=RescueWorld(seed=123)
        self.assertEqual(len(world.lidar_scans),3)
        self.assertTrue(all(len(s)>0 for s in world.lidar_scans))
    def test_metrics(self):
        world=RescueWorld(seed=123)
        self.assertEqual(mission_snapshot(world)["survivors_total"],len(world.survivors))
if __name__=="__main__": unittest.main()
