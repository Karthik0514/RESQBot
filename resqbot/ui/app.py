"""RESQBOT V8 professional command dashboard."""
import pygame
from resqbot.core.config import *
from resqbot.simulation.world import RescueWorld
from resqbot.services.exporter import export_mission
from resqbot.analytics.metrics import mission_snapshot

class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("RESQBOT V8 | Autonomous Disaster Response Command")
        self.screen=pygame.display.set_mode((WIDTH,HEIGHT))
        self.clock=pygame.time.Clock()
        self.font=pygame.font.SysFont("segoeui",15)
        self.small=pygame.font.SysFont("segoeui",12)
        self.tiny=pygame.font.SysFont("segoeui",10)
        self.heading=pygame.font.SysFont("segoeui",25,bold=True)
        self.subheading=pygame.font.SysFont("segoeui",15,bold=True)
        self.world=RescueWorld()
        self.accumulator=0.0
        self.show_lidar=True; self.show_paths=True; self.show_occupancy=False

    def text(self,value,x,y,color=WHITE,font=None):
        self.screen.blit((font or self.font).render(str(value),True,color),(x,y))
    def panel(self,rect,color=PANEL,radius=12,border=GRID):
        pygame.draw.rect(self.screen,color,rect,border_radius=radius)
        pygame.draw.rect(self.screen,border,rect,1,border_radius=radius)
    def pill(self,x,y,label,color,width=None):
        width=width or self.tiny.size(label)[0]+18
        pygame.draw.rect(self.screen,color,(x,y,width,22),border_radius=11)
        self.text(label,x+9,y+5,(9,18,29),self.tiny)
    def metric_card(self,x,y,width,label,value,accent):
        self.panel(pygame.Rect(x,y,width,76),PANEL_ALT,9,(43,60,82))
        pygame.draw.rect(self.screen,accent,(x,y,4,76),border_radius=2)
        self.text(label.upper(),x+13,y+12,MUTED,self.tiny)
        self.text(value,x+13,y+34,WHITE,self.subheading)

    def draw_header(self):
        pygame.draw.rect(self.screen,(13,22,36),(0,0,WIDTH,104))
        pygame.draw.line(self.screen,(39,57,79),(24,103),(WIDTH-24,103),1)
        self.text("RESQBOT",28,19,WHITE,self.heading)
        self.text("AUTONOMOUS DISASTER RESPONSE  /  MULTI-AGENT ROBOTICS",30,55,MUTED,self.tiny)
        self.pill(30,76,"V8  •  ADVANCED SIMULATION",CYAN,178)
        w=self.world
        label="MISSION ACTIVE" if w.running else ("MISSION COMPLETE" if w.complete else "STANDBY")
        self.pill(830,26,label,GREEN if w.complete else (CYAN if w.running else YELLOW),140)
        self.text("LOCAL SIMULATION  •  NO HARDWARE REQUIRED",830,58,MUTED,self.tiny)
        pygame.draw.circle(self.screen,GREEN,(1172,38),5)
        self.text("ONLINE",1182,32,GREEN,self.tiny)

    def draw_map(self):
        w=self.world
        self.panel(pygame.Rect(MAP_X-10,MAP_Y-10,COLS*CELL+20,ROWS*CELL+20),(14,24,39),10,(43,61,83))
        self.text("LIVE DISASTER FIELD",MAP_X,MAP_Y-34,WHITE,self.subheading)
        self.text("GRID MAP  /  25 × 18 CELLS",MAP_X+205,MAP_Y-31,MUTED,self.tiny)
        if self.show_lidar:
            for idx,scan in enumerate(w.lidar_scans):
                ox,oy=w.robot_positions[idx]
                origin=(MAP_X+ox*CELL+CELL//2,MAP_Y+oy*CELL+CELL//2)
                for cells,hit in scan:
                    if cells:
                        ex,ey=cells[-1]
                        end=(MAP_X+ex*CELL+CELL//2,MAP_Y+ey*CELL+CELL//2)
                        pygame.draw.line(self.screen,w.robot_colors[idx],origin,end,1)
        for y in range(ROWS):
            for x in range(COLS):
                p=(x,y); r=pygame.Rect(MAP_X+x*CELL,MAP_Y+y*CELL,CELL-1,CELL-1)
                if p not in w.visible: color=UNKNOWN
                elif p in w.walls: color=RUBBLE
                elif p in w.hazards: color=FIRE
                else: color=FLOOR
                if self.show_occupancy:
                    state=w.occupancy.state(x,y)
                    if state==w.occupancy.OCCUPIED: color=(93,108,130)
                    elif state==w.occupancy.FREE: color=(37,78,79)
                pygame.draw.rect(self.screen,color,r,border_radius=3)
                if p in w.known_hazards:
                    level=w.known_hazard_levels.get(p,1)
                    ring=(255,215,100) if level==1 else (255,155,75) if level==2 else RED
                    pygame.draw.circle(self.screen,ring,r.center,5+level,2)
                if p in w.found:
                    pygame.draw.circle(self.screen,SURVIVOR,r.center,7)
                    pygame.draw.circle(self.screen,(65,43,20),r.center,7,1)
                    self.text("+",r.centerx-4,r.centery-7,(65,43,20),self.tiny)
                if p==w.base: pygame.draw.rect(self.screen,GREEN,r.inflate(-9,-9),border_radius=3)
                if p in w.visited and p not in w.found and p!=w.base:
                    pygame.draw.circle(self.screen,(115,150,177),r.center,2)
                pygame.draw.rect(self.screen,GRID,r,1,border_radius=3)
        if self.show_paths:
            for idx,route in enumerate(w.robot_paths):
                if len(route)>1:
                    pts=[(MAP_X+x*CELL+CELL//2,MAP_Y+y*CELL+CELL//2) for x,y in route]
                    pygame.draw.lines(self.screen,w.robot_colors[idx],False,pts,3)
        for idx,(rx,ry) in enumerate(w.robot_positions):
            center=(MAP_X+rx*CELL+CELL//2,MAP_Y+ry*CELL+CELL//2)
            pygame.draw.circle(self.screen,(8,17,28),center,12)
            pygame.draw.circle(self.screen,w.robot_colors[idx],center,9)
            pygame.draw.circle(self.screen,WHITE,center,9,1)
            self.text(str(idx+1),center[0]-3,center[1]-5,(8,17,28),self.tiny)
            if w.robot_failure_ticks[idx]>0: pygame.draw.circle(self.screen,RED,center,14,2)

    def draw_legend_controls(self):
        y=MAP_Y+ROWS*CELL+15
        items=[(ROBOT,"ROBOT"),(RUBBLE,"RUBBLE"),(FIRE,"HAZARD"),(SURVIVOR,"SURVIVOR"),(PATH,"ROUTE"),(UNKNOWN,"UNKNOWN")]
        x=MAP_X
        for color,label in items:
            pygame.draw.rect(self.screen,color,(x,y+2,10,10),border_radius=2)
            self.text(label,x+15,y,MUTED,self.tiny); x+=95
        y+=30
        self.text("MISSION CONTROLS",MAP_X,y,WHITE,self.subheading)
        controls=[("SPACE","START / PAUSE"),("N","NEW SCENARIO"),("R","RESET"),("O","ADD RUBBLE"),
                  ("E","EXPORT DATA"),("L","LIDAR"),("P","PATHS"),("M","MAP LAYER")]
        for i,(key,label) in enumerate(controls):
            xx=MAP_X+(i%4)*154; yy=y+27+(i//4)*39
            self.panel(pygame.Rect(xx,yy,143,31),PANEL_ALT,7,(43,60,82))
            self.pill(xx+7,yy+5,key,CYAN,34)
            self.text(label,xx+49,yy+9,MUTED,self.tiny)

    def draw_fleet(self):
        w=self.world; x=PANEL_X
        self.text("FLEET TELEMETRY",x,126,WHITE,self.subheading)
        self.text("LIVE STATUS  /  3 AUTONOMOUS AGENTS",x+225,130,MUTED,self.tiny)
        for i in range(3):
            y=154+i*91
            self.panel(pygame.Rect(x,y,490,80),PANEL_ALT,9,(42,59,81))
            pygame.draw.circle(self.screen,w.robot_colors[i],(x+23,y+23),7)
            self.text(f"RESCUE UNIT 0{i+1}",x+40,y+12,WHITE,self.subheading)
            state=("FAULT / RECOVERY" if w.robot_failure_ticks[i]>0 else
                   "RETURNING TO BASE" if w.robot_returning[i] else
                   "ASSISTING SURVIVOR" if w.robot_positions[i] in w.found else
                   "AUTONOMOUS EXPLORATION" if w.running else "STANDBY")
            self.text(state,x+40,y+38,MUTED,self.tiny)
            battery=max(0,int(w.robot_battery[i]))
            pygame.draw.rect(self.screen,(43,58,77),(x+315,y+17,145,9),border_radius=5)
            pygame.draw.rect(self.screen,GREEN if battery>35 else RED,(x+315,y+17,int(145*battery/100),9),border_radius=5)
            self.text(f"{battery}% BATTERY",x+315,y+35,GREEN if battery>35 else RED,self.tiny)
            self.text(f"POS {w.robot_positions[i]}  •  {w.robot_steps[i]} STEPS",x+315,y+53,MUTED,self.tiny)

    def draw_analytics(self):
        w=self.world; x=PANEL_X; m=mission_snapshot(w)
        self.text("MISSION INTELLIGENCE",x,438,WHITE,self.subheading)
        cards=[
          (x,466,150,"SURVIVORS FOUND",f"{m['survivors_detected']}/{m['survivors_total']}",SURVIVOR),
          (x+164,466,150,"ASSISTED",str(m['survivors_assisted']),GREEN),
          (x+328,466,162,"MAP COVERAGE",f"{m['map_coverage_pct']}%",BLUE),
          (x,552,150,"DISTANCE",f"{m['distance_cells']} cells",CYAN),
          (x+164,552,150,"HAZARD EVENTS",str(m['hazard_events']),FIRE),
          (x+328,552,162,"AVG BATTERY",f"{m['mean_battery_pct']}%",PURPLE)]
        for args in cards:self.metric_card(*args)
        self.text("EXPLORATION COVERAGE",x,647,MUTED,self.tiny)
        pygame.draw.rect(self.screen,(43,58,77),(x,668,470,10),border_radius=5)
        pygame.draw.rect(self.screen,BLUE,(x,668,int(470*m['map_coverage_pct']/100),10),border_radius=5)
        self.text(f"OCCUPANCY CELLS MAPPED: {w.occupancy.known_cells()}  •  LIDAR SCANS: {w.occupancy.updates}",x,689,MUTED,self.tiny)

    def draw(self):
        self.screen.fill(BG); self.draw_header(); self.draw_map()
        self.draw_legend_controls(); self.draw_fleet(); self.draw_analytics()
        pygame.draw.line(self.screen,(39,57,79),(24,790),(WIDTH-24,790),1)
        self.text("RESQBOT V8  •  MODULAR MULTI-ROBOT RESCUE SIMULATION",28,798,MUTED,self.tiny)
        self.text("SYNTHETIC SENSORS / SIMULATED TRIAGE / ACADEMIC PROTOTYPE",720,798,MUTED,self.tiny)
        pygame.display.flip()

    def handle_key(self,key):
        w=self.world
        if key==pygame.K_ESCAPE:return False
        if key==pygame.K_SPACE:
            w.running=not w.running
            w.status="Autonomous mission running" if w.running else "Mission paused"
        elif key==pygame.K_n:w.generate()
        elif key==pygame.K_r:w.__init__()
        elif key==pygame.K_o:w.add_obstacle()
        elif key==pygame.K_e:export_mission(w)
        elif key==pygame.K_l:self.show_lidar=not self.show_lidar
        elif key==pygame.K_p:self.show_paths=not self.show_paths
        elif key==pygame.K_m:self.show_occupancy=not self.show_occupancy
        return True

    def run(self):
        active=True
        while active:
            dt=self.clock.tick(FPS)/1000
            for event in pygame.event.get():
                if event.type==pygame.QUIT:active=False
                elif event.type==pygame.KEYDOWN:active=self.handle_key(event.key)
            if self.world.running:
                self.accumulator+=dt
                if self.accumulator>=MOVE_INTERVAL:
                    self.world.multi_tick(); self.accumulator=0.0
            self.draw()
        pygame.quit()
