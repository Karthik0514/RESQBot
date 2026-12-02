"""RESQBOT V8 — polished local Streamlit mission-control dashboard."""
import csv, io, json, random
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit_autorefresh import st_autorefresh
from resqbot.simulation.world import RescueWorld
from resqbot.analytics.metrics import mission_snapshot
from resqbot.services.exporter import mission_snapshot as export_snapshot
from resqbot.core.config import COLS, ROWS

st.set_page_config(page_title="RESQBOT | Mission Control", page_icon="🚨", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{--bg:#080d18;--panel:#111a2a;--line:#293b55;--muted:#91a1b8;--text:#edf3fc;--cyan:#45d6e8;--green:#48d6a0}
html,body,[class*="css"]{font-family:'Manrope',sans-serif}
.stApp{background:radial-gradient(ellipse at 12% 0%,#17263d 0%,#080d18 48%);color:var(--text)}
[data-testid="stHeader"]{background:rgba(8,13,24,.85)}
[data-testid="stSidebar"]{background:#0c1422;border-right:1px solid #233149}
.block-container{padding-top:1.25rem;max-width:1600px}
h1,h2,h3{color:#f1f6ff!important;letter-spacing:-.035em}
div[data-testid="stMetric"]{background:linear-gradient(145deg,#17243a,#111a2a);border:1px solid #2a3b55;padding:14px 16px;border-radius:14px}
div[data-testid="stMetricLabel"]{color:#9aabc2!important;font-size:.74rem;text-transform:uppercase;letter-spacing:.08em}
div[data-testid="stMetricValue"]{color:#f4f8ff!important;font-weight:800}
div[data-testid="stButton"] button,div[data-testid="stDownloadButton"] button{border-radius:10px;border:1px solid #30445f;font-weight:700;min-height:2.55rem;background:#17253a;color:#edf5ff}
div[data-testid="stButton"] button:hover,div[data-testid="stDownloadButton"] button:hover{border-color:#45d6e8;color:#45d6e8}
div[data-testid="stButton"] button[kind="primary"]{background:#147e91;border-color:#25b7c8;color:white}
div[data-testid="stProgress"]>div>div{background:#45d6e8}
hr{border-color:#26364d}
.hero{background:linear-gradient(110deg,rgba(23,43,67,.96),rgba(15,25,42,.92));border:1px solid #2b405d;border-radius:18px;padding:22px 26px;margin-bottom:18px}
.eyebrow{color:#8fa2bc;text-transform:uppercase;letter-spacing:.14em;font-size:.67rem;font-weight:800}
.hero-title{font-size:1.8rem;font-weight:800;letter-spacing:-.05em;color:#f4f8ff}
.hero-sub{color:#9fb0c8;font-size:.85rem;margin-top:4px}
.panel-title{font-size:1rem;font-weight:800;color:#edf3fc;margin:0 0 3px}
.panel-sub{font-size:.74rem;color:#8fa2bc;margin-bottom:12px}
.robot-card{border:1px solid #293b54;background:linear-gradient(145deg,#17243a,#111a2a);border-radius:13px;padding:13px 14px;margin-bottom:9px}
.tag{display:inline-block;padding:6px 10px;border-radius:99px;font-size:.68rem;font-weight:800;letter-spacing:.04em;background:#163849;color:#7de8f2}
footer{visibility:hidden}
</style>
""", unsafe_allow_html=True)

if "world" not in st.session_state:
    st.session_state.world=RescueWorld(seed=42)
    st.session_state.seed=42
    st.session_state.tick=0
world=st.session_state.world

def new_world(seed=None):
    seed=seed if seed is not None else random.randint(1,999999)
    st.session_state.seed=int(seed)
    st.session_state.world=RescueWorld(seed=int(seed))
    st.session_state.tick=0

def advance(n=1):
    w=st.session_state.world
    if w.complete:return
    w.running=True
    for _ in range(n):
        if w.complete:break
        w.multi_tick()
        st.session_state.tick+=1
    if not w.complete:w.running=True

# Sidebar: mission controls and export
with st.sidebar:
    st.markdown('<div class="eyebrow">RESQBOT / CONTROL PANEL</div>',unsafe_allow_html=True)
    st.markdown("## Mission controls")
    c1,c2=st.columns(2)
    if c1.button("▶ Deploy",type="primary",use_container_width=True):
        world.running=True; world.status="Autonomous mission deployed"; st.rerun()
    if c2.button("Ⅱ Pause",use_container_width=True):
        world.running=False; world.status="Mission paused by operator"; st.rerun()
    c1,c2=st.columns(2)
    if c1.button("＋ Step",use_container_width=True):
        was=world.running; advance(1); world.running=was and not world.complete; st.rerun()
    if c2.button("» 10 ticks",use_container_width=True):
        was=world.running; advance(10); world.running=was and not world.complete; st.rerun()
    if st.button("↻ Generate new scenario",use_container_width=True):
        new_world(); st.rerun()
    if st.button("Reset same scenario",use_container_width=True):
        new_world(st.session_state.seed); st.rerun()
    st.divider()
    st.markdown("### Map layers")
    show_paths=st.toggle("Planned paths",True)
    show_lidar=st.toggle("LiDAR rays",False)
    show_occ=st.toggle("Occupancy grid",False)
    show_unknown=st.toggle("Unknown cells",True)
    st.divider()
    st.markdown("### Scenario")
    st.metric("Scenario seed",st.session_state.seed)
    data=export_snapshot(world)
    st.download_button("↓ Mission JSON",json.dumps(data,indent=2),file_name="resqbot_mission.json",mime="application/json",use_container_width=True)
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=list(data["robots"][0].keys()))
    writer.writeheader(); writer.writerows(data["robots"])
    st.download_button("↓ Fleet telemetry CSV",buf.getvalue(),file_name="resqbot_fleet.csv",mime="text/csv",use_container_width=True)
    st.caption("Local simulation · Synthetic sensors and triage")

# Live simulation: one engine tick per timed rerun
if world.running and not world.complete:
    st_autorefresh(interval=850,limit=None,key="resqbot_refresh")
    advance(1)

status=("MISSION COMPLETE" if world.complete else "LIVE SIMULATION" if world.running else "STANDBY / PAUSED")
status_color="#48d6a0" if world.complete else "#45d6e8" if world.running else "#ffbf69"
st.markdown(f"""
<div class="hero"><div style="display:flex;justify-content:space-between;gap:15px;flex-wrap:wrap">
<div><div class="eyebrow">AUTONOMOUS DISASTER RESPONSE SYSTEM · V8</div>
<div class="hero-title">Mission Control Center</div>
<div class="hero-sub">Cooperative multi-agent search · simulated LiDAR · risk-aware navigation · mission analytics</div></div>
<div style="text-align:right;padding-top:10px"><span class="tag" style="color:{status_color};background:#182b40">{status}</span>
<div class="hero-sub" style="margin-top:10px">SCENARIO {st.session_state.seed:06d} · TICK {st.session_state.tick:04d}</div></div></div></div>
""",unsafe_allow_html=True)

m=mission_snapshot(world)
k=st.columns(5)
k[0].metric("Survivors detected",f'{m["survivors_detected"]}/{m["survivors_total"]}',f'{m["detection_rate_pct"]:.1f}% detection')
k[1].metric("Survivors assisted",f'{m["survivors_assisted"]}/{m["survivors_total"]}',f'{m["assisted_rate_pct"]:.1f}% assisted')
k[2].metric("Map coverage",f'{m["map_coverage_pct"]:.1f}%')
k[3].metric("Fleet battery",f'{m["mean_battery_pct"]:.1f}%')
k[4].metric("Hazard events",str(m["hazard_events"]))
st.progress(m["survivors_assisted"]/max(1,m["survivors_total"]),text="Survivor assistance progress")

left,right=st.columns([1.55,1],gap="large")
with left:
    st.markdown('<div class="panel-title">Live disaster environment</div><div class="panel-sub">Interactive digital-twin grid · hover over a cell for map intelligence</div>',unsafe_allow_html=True)
    fig=go.Figure()
    groups={
      "Unexplored":([],"#172338"),"Explored floor":([],"#34465d"),
      "Rubble":([],"#9b8067"),"Fire / hazard":([],"#f16f57"),
      "Base":([],"#4bd5a2"),"Detected survivor":([],"#ffc66d")}
    for y in range(ROWS):
      for x in range(COLS):
        p=(x,y)
        if p==world.base:g="Base"
        elif p in world.known_blocked:g="Rubble"
        elif p in world.known_hazards:g="Fire / hazard"
        elif p in world.found:g="Detected survivor"
        elif p in world.visible or p in world.visited:g="Explored floor"
        else:g="Unexplored"
        if not show_unknown and g=="Unexplored":continue
        if show_occ and g not in ("Base","Detected survivor","Fire / hazard"):
          state=world.occupancy.state(x,y)
          if state==world.occupancy.OCCUPIED:g="Rubble"
          elif state==world.occupancy.FREE:g="Explored floor"
        groups[g][0].append((x,y))
    for name,(cells,color) in groups.items():
      if cells:
        fig.add_trace(go.Scatter(x=[x+.5 for x,y in cells],y=[y+.5 for x,y in cells],
          mode="markers",name=name,marker=dict(symbol="square",size=22,color=color,line=dict(color="#1a293d",width=.7)),
          text=[f"{name}<br>Grid ({x},{y})" for x,y in cells],hovertemplate="%{text}<extra></extra>"))
    palette=["#54c9f4","#bd9bff","#60ddb0"]
    if show_paths:
      for i,route in enumerate(world.robot_paths):
        if len(route)>1:
          fig.add_trace(go.Scatter(x=[p[0]+.5 for p in route],y=[p[1]+.5 for p in route],mode="lines",
            line=dict(color=palette[i],width=2.5,dash="dot"),name=f"R{i+1} route",hoverinfo="skip",showlegend=False))
    if show_lidar:
      for i,scan in enumerate(world.lidar_scans):
        rx,ry=world.robot_positions[i]
        for cells,hit in scan:
          if cells:
            ex,ey=cells[-1]
            fig.add_trace(go.Scatter(x=[rx+.5,ex+.5],y=[ry+.5,ey+.5],mode="lines",
              line=dict(color=palette[i],width=1),opacity=.24,hoverinfo="skip",showlegend=False))
    for i,(rx,ry) in enumerate(world.robot_positions):
      fig.add_trace(go.Scatter(x=[rx+.5],y=[ry+.5],mode="markers+text",name=f"Robot {i+1}",text=[f"R{i+1}"],
        textposition="middle center",textfont=dict(size=10,color="#07111d"),
        marker=dict(size=24,color=palette[i],line=dict(color="#f2f7ff",width=2)),
        hovertemplate=f"Robot {i+1}<br>Position ({rx},{ry})<extra></extra>"))
    fig.update_layout(height=650,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#0c1626",
      margin=dict(l=4,r=4,t=5,b=5),font=dict(family="Manrope",color="#dce8f8",size=10),
      legend=dict(orientation="h",y=-.08,x=0,font=dict(size=9),bgcolor="rgba(0,0,0,0)"),
      xaxis=dict(range=[0,COLS],showgrid=True,gridcolor="#1b2a3e",showticklabels=False,fixedrange=True),
      yaxis=dict(range=[ROWS,0],showgrid=True,gridcolor="#1b2a3e",showticklabels=False,scaleanchor="x",scaleratio=1,fixedrange=True),
      hoverlabel=dict(bgcolor="#17253a",bordercolor="#45d6e8",font_color="#edf5ff"))
    st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False,"scrollZoom":False})
    st.caption("Only discovered hazards, rubble and survivors are displayed. Hidden survivors remain unknown.")

with right:
    st.markdown('<div class="panel-title">Fleet operations</div><div class="panel-sub">Autonomous agent health and telemetry</div>',unsafe_allow_html=True)
    for i in range(3):
      bat=max(0,min(100,world.robot_battery[i])); failed=world.robot_failure_ticks[i]>0
      state=f"FAULT RECOVERY · {world.robot_failure_ticks[i]} TICKS" if failed else "RETURNING TO CHARGE" if world.robot_returning[i] else "AUTONOMOUS / ACTIVE" if world.running else "STANDBY"
      color="#ff7881" if failed else "#ffbf69" if world.robot_returning[i] else "#60ddb0"
      st.markdown(f"""<div class="robot-card">
      <div style="display:flex;justify-content:space-between"><b style="color:{palette[i]}">● &nbsp;RESCUE UNIT 0{i+1}</b><span style="color:{color};font-size:.65rem;font-weight:800">{state}</span></div>
      <div style="display:flex;justify-content:space-between;margin-top:10px;color:#9aabc2;font-size:.7rem"><span>BATTERY</span><b style="color:#edf3fc">{bat:.0f}%</b></div>
      <div style="height:7px;background:#26364d;border-radius:99px;margin-top:5px;overflow:hidden"><div style="height:100%;width:{bat}%;background:{'#48d6a0' if bat>35 else '#ff6b75'}"></div></div>
      <div style="display:flex;justify-content:space-between;margin-top:9px;color:#8fa2bc;font-size:.68rem"><span>GRID {world.robot_positions[i]}</span><span>{world.robot_steps[i]} MOVES</span></div></div>""",unsafe_allow_html=True)
    st.markdown('<div class="panel-title" style="margin-top:18px">Mission status</div>',unsafe_allow_html=True)
    st.info(world.status,icon="🛰️")
    q=st.columns(2)
    q[0].metric("Communication links",m["communication_links"])
    q[1].metric("LiDAR scan updates",world.occupancy.updates)
    q[0].metric("Mapped cells",world.occupancy.known_cells())
    q[1].metric("Total robot steps",m["movement_steps"])

st.divider()
st.markdown("## Mission intelligence")
st.markdown('<div class="panel-sub">Operational performance indicators for this simulation run</div>',unsafe_allow_html=True)
a,b,c=st.columns([1,1,1.2],gap="large")
with a:
  st.markdown("**Survivor response**")
  df=pd.DataFrame({"Stage":["Detected","Assisted","Not detected"],"Count":[len(world.found),len(world.rescued),max(0,len(world.survivors)-len(world.found))]})
  chart=go.Figure(go.Bar(x=df.Count,y=df.Stage,orientation="h",marker_color=["#ffc66d","#48d6a0","#40516a"],text=df.Count,textposition="outside"))
  chart.update_layout(height=230,margin=dict(l=0,r=20,t=5,b=5),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(color="#dce8f8"),xaxis=dict(showgrid=True,gridcolor="#25344b"),yaxis=dict(showgrid=False),showlegend=False)
  st.plotly_chart(chart,use_container_width=True,config={"displayModeBar":False})
with b:
  st.markdown("**Fleet battery**")
  chart=go.Figure(go.Bar(x=[f"R{i+1}" for i in range(3)],y=world.robot_battery,marker_color=palette,text=[f"{v:.0f}%" for v in world.robot_battery],textposition="outside"))
  chart.update_layout(height=230,margin=dict(l=0,r=8,t=5,b=5),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(color="#dce8f8"),yaxis=dict(range=[0,115],ticksuffix="%",showgrid=True,gridcolor="#25344b"),xaxis=dict(showgrid=False),showlegend=False)
  st.plotly_chart(chart,use_container_width=True,config={"displayModeBar":False})
with c:
  st.markdown("**Robot telemetry**")
  telemetry=pd.DataFrame([{"Robot":f"R{i+1}","X":p[0],"Y":p[1],"Battery %":round(world.robot_battery[i],1),"Steps":world.robot_steps[i],"Returning":world.robot_returning[i],"Fault ticks":world.robot_failure_ticks[i]} for i,p in enumerate(world.robot_positions)])
  st.dataframe(telemetry,use_container_width=True,hide_index=True,height=230)
with st.expander("Survivor intelligence register"):
  rows=[{"Grid":str(p),"Detection":"Detected" if p in world.found else "Not detected",
         "Synthetic priority":world.triage.get(p,"UNKNOWN") if p in world.found else "—",
         "Confidence":world.detection_confidence.get(p,"—"),
         "Assistance":"Assisted" if p in world.rescued else "Pending"} for p in sorted(world.survivors)]
  st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
st.markdown('<div style="margin-top:25px;padding:14px 4px;border-top:1px solid #25344b;color:#778ba6;font-size:.68rem;display:flex;justify-content:space-between;flex-wrap:wrap"><span>RESQBOT V8 · AUTONOMOUS DISASTER RESPONSE RESEARCH SIMULATOR</span><span>SYNTHETIC SENSORS / TRIAGE · NOT FIELD VALIDATED</span></div>',unsafe_allow_html=True)
