"""Lightweight 2D ray-cast LiDAR simulator."""
import math

def cast_scan(origin, obstacles, cols, rows, max_range=7.0, rays=32):
    """Return (cells, hit) per ray; cells are sampled grid coordinates."""
    ox,oy=origin
    result=[]
    for i in range(rays):
        angle=2*math.pi*i/rays
        dx,dy=math.cos(angle),math.sin(angle)
        cells=[]; last=None; hit=False
        for step in range(1,int(max_range*4)+1):
            distance=step/4
            x,y=int(round(ox+dx*distance)),int(round(oy+dy*distance))
            cell=(x,y)
            if not (0<=x<cols and 0<=y<rows): break
            if cell!=last: cells.append(cell); last=cell
            if cell in obstacles: hit=True; break
        result.append((cells,hit))
    return result
