"""Log-odds occupancy grid updated from simulated range scans."""
import math
class OccupancyGrid:
    UNKNOWN,FREE,OCCUPIED=0,1,2
    def __init__(self,cols,rows):
        self.cols,self.rows=cols,rows
        self.log_odds=[[0.0 for _ in range(cols)] for _ in range(rows)]
        self.updates=0
    def update_scan(self,scan):
        for cells,hit in scan:
            if not cells: continue
            for x,y in (cells[:-1] if hit else cells): self._add(x,y,-0.45)
            if hit: self._add(*cells[-1],0.85)
        self.updates+=1
    def _add(self,x,y,delta):
        if 0<=x<self.cols and 0<=y<self.rows:
            self.log_odds[y][x]=max(-4.0,min(4.0,self.log_odds[y][x]+delta))
    def probability(self,x,y):
        value=self.log_odds[y][x]
        return 1/(1+math.exp(-value))
    def state(self,x,y):
        p=self.probability(x,y)
        if p>=0.60:return self.OCCUPIED
        if p<=0.40:return self.FREE
        return self.UNKNOWN
    def known_cells(self):
        return sum(self.state(x,y)!=self.UNKNOWN for y in range(self.rows) for x in range(self.cols))
