# Cleaned content of d:\marco-code\spacesim\rocket_sim.py
import numpy as np
from scipy.integrate import solve_ivp
from skyfield.api import load, wgs84
import dash
from dash import dcc, html
from dash.dependencies import Input, Output, State
import plotly.graph_objects as go

eph = load('de421.bsp')
sun_body = eph['sun']
earth_body = eph['earth']
planets_map = {
    'Mercury': eph['mercury'],
    'Venus': eph['venus'],
    'Earth': eph['earth'],
    'Mars': eph['mars_barycenter']
}
ts = load.timescale()

G_MU = {
    'Sun': 132712440018.0, 'Earth': 398600.4418, 
    'Mercury': 22032.0, 'Venus': 324859.0, 'Mars': 42828.37
}
EARTH_R = 6371.0

app = dash.Dash(__name__)

app.layout = html.Div(style={'backgroundColor': '#111', 'color': '#fff', 'fontFamily': 'sans-serif', 'padding': '10px', 'display': 'flex', 'height': '95vh'}, children=[
    html.Div(style={'width': '25%', 'backgroundColor': '#222', 'padding': '15px', 'borderRadius': '8px', 'overflowY': 'auto', 'marginRight': '10px'}, children=[
        html.H3("🚀 Launch Control Panel", style={'borderBottom': '1px solid #444', 'paddingBottom': '10px'}),
        html.Label("Launch Epoch (UTC)"),
        dcc.Input(id='epoch-input', type='text', value='2026-05-31 09:15:00', style={'width': '95%', 'marginBottom': '10px', 'backgroundColor': '#333', 'color': '#fff', 'border': '1px solid #555'}),
        html.Label("Launch Lat / Lon"),
        html.Div([
            dcc.Input(id='lat-input', type='number', value=28.5241, style={'width': '45%', 'backgroundColor': '#333', 'color': '#fff'}),
            dcc.Input(id='lon-input', type='number', value=-80.6509, style={'width': '45%', 'backgroundColor': '#333', 'color': '#fff'})
        ], style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '10px'}),
        html.H4("Rocket Specs & Multi-Stage Configuration", style={'borderBottom': '1px solid #444'}),
        html.Label("Total Initial Mass (kg)"),
        dcc.Input(id='total-mass', type='number', value=500000, style={'width': '95%', 'marginBottom': '10px'}),
        html.P("Stage 1 Configuration", style={'fontWeight': 'bold', 'color': '#ff4d4d', 'margin': '5px 0'}),
        html.Label("Thrust (N) | Burn Time (s)"),
        html.Div([
            dcc.Input(id='s1-thrust', type='number', value=7500000, style={'width': '45%'}),
            dcc.Input(id='s1-time', type='number', value=150, style={'width': '45%'})
        ], style={'display': 'flex', 'justifyContent': 'space-between'}),
        html.P("Stage 2 Configuration", style={'fontWeight': 'bold', 'color': '#ffa500', 'margin': '5px 0'}),
        html.Div([
            dcc.Input(id='s2-thrust', type='number', value=1200000, style={'width': '45%'}),
            dcc.Input(id='s2-time', type='number', value=300, style={'width': '45%'})
        ], style={'display': 'flex', 'justifyContent': 'space-between'}),
        html.P("Stage 3 Configuration (Vacuum)", style={'fontWeight': 'bold', 'color': '#00ffff', 'margin': '5px 0'}),
        html.Div([
            dcc.Input(id='s3-thrust', type='number', value=300000, style={'width': '45%'}),
            dcc.Input(id='s3-time', type='number', value=400, style={'width': '45%'})
        ], style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '20px'}),
        html.Button("RUN SIMULATION", id='run-btn', n_clicks=0, style={'width': '100%', 'padding': '10px', 'backgroundColor': '#007bff', 'color': 'white', 'border': 'none', 'borderRadius': '5px', 'cursor': 'pointer', 'fontWeight': 'bold'})
    ]),
    html.Div(style={'width': '50%', 'position': 'relative'}, children=[
        html.Div("Solar System Trajectory View", style={'position': 'absolute', 'top': '10px', 'left': '20px', 'zIndex': '10', 'fontSize': '18px', 'fontWeight': 'bold'}),
        dcc.Graph(id='sky-3d-plot', style={'height': '100%'})
    ]),
    html.Div(style={'width': '25%', 'backgroundColor': '#1a1a1a', 'padding': '15px', 'borderRadius': '8px', 'display': 'flex', 'flexDirection': 'column', 'justifyContent': 'space-between'}, children=[
        html.Div([
            html.H3("📊 Real-time Telemetry (HUD)", style={'borderBottom': '1px solid #444', 'paddingBottom': '10px', 'color': '#00ff00'}),
            html.Div(id='telemetry-output', style={'lineHeight': '1.8', 'fontFamily': 'monospace', 'fontSize': '13px'})
        ]),
        html.Div([
            html.H4("🌌 Planetary Position Table (Relative to Sun)", style={'borderBottom': '1px solid #444', 'color': '#aaa', 'fontSize': '12px'}),
            html.Div(id='planet-table-output')
        ])
    ])
])

@app.callback(
    [Output('sky-3d-plot', 'figure'),
     Output('telemetry-output', 'children'),
     Output('planet-table-output', 'children')],
    [Input('run-btn', 'n_clicks')],
    [State('epoch-input', 'value'), State('lat-input', 'value'), State('lon-input', 'value'),
     State('total-mass', 'value'),
     State('s1-thrust', 'value'), State('s1-time', 'value'),
     State('s2-thrust', 'value'), State('s2-time', 'value'),
     State('s3-thrust', 'value'), State('s3-time', 'value')]
)
def execute_simulation(n_clicks, epoch_str, lat, lon, total_m, s1_f, s1_t, s2_f, s2_t, s3_f, s3_t):
    try:
        yr, mo, dy = map(int, epoch_str.split(' ')[0].split('-'))
        hr, mn, sc = map(int, epoch_str.split(' ')[1].split(':'))
        sim_time = ts.utc(yr, mo, dy, hr, mn, sc)
    except:
        sim_time = ts.utc(2026, 5, 31, 9, 15, 0)
    planet_positions = {}
    sun_pos = sun_body.at(sim_time).position.km
    for name, body in planets_map.items():
        planet_positions[name] = body.at(sim_time).position.km - sun_pos
    launch_site = earth_body + wgs84.latlon(lat, lon)
    site_astrometric = launch_site.at(sim_time)
    rocket_pos_0 = site_astrometric.position.km - sun_pos
    rocket_vel_0 = site_astrometric.velocity.km_per_s
    def n_body_dynamics(t, state):
        x, y, z, vx, vy, vz, mass = state
        r_r = np.array([x, y, z])
        r_sun_mag = np.linalg.norm(r_r)
        acc = - (G_MU['Sun'] / r_sun_mag**3) * r_r
        for name, p_pos in planet_positions.items():
            r_p = r_r - p_pos
            acc += - (G_MU[name] / np.linalg.norm(r_p)**3) * r_p
        thrust = 0.0
        mdot = 0.0
        if t <= s1_t:
            thrust, mdot = s1_f, s1_f / 3000.0
        elif t <= (s1_t + s2_t):
            thrust, mdot = s2_f, s2_f / 3500.0
        elif t <= (s1_t + s2_t + s3_t):
            thrust, mdot = s3_f, s3_f / 4000.0
        if thrust > 0 and mass > 0:
            r_from_earth = r_r - planet_positions['Earth']
            dir_vec = r_from_earth / np.linalg.norm(r_from_earth)
            acc += ((thrust / mass) / 1000.0) * dir_vec
        return [vx, vy, vz, acc[0], acc[1], acc[2], -mdot]
    state_0 = [rocket_pos_0[0], rocket_pos_0[1], rocket_pos_0[2], rocket_vel_0[0], rocket_vel_0[1], rocket_vel_0[2], total_m]
    sol = solve_ivp(n_body_dynamics, (0, 2000), state_0, t_eval=np.linspace(0, 2000, 400), method='RK45')
    fig = go.Figure()
    fig.add_trace(go.Scatter3d(x=[0], y=[0], z=[0], mode='markers', marker=dict(size=12, color='orange', glow=dict(enabled=True)), name='Sun'))
    p_colors = {'Mercury': 'gray', 'Venus': 'gold', 'Earth': '#00a8ff', 'Mars': '#ff4d4d'}
    for name, pos in planet_positions.items():
        fig.add_trace(go.Scatter3d(x=[pos[0]], y=[pos[1]], z=[pos[2]], mode='markers+text', marker=dict(size=7, color=p_colors[name]), text=[name], textposition="top center", name=name))
        r_orb = np.linalg.norm(pos)
        theta = np.linspace(0, 2*np.pi, 100)
        fig.add_trace(go.Scatter3d(x=r_orb*np.cos(theta), y=r_orb*np.sin(theta), z=np.zeros(100), mode='lines', line=dict(color='rgba(100,100,100,0.2)', width=2), showlegend=False))
    fig.add_trace(go.Scatter3d(x=sol.y[0], y=sol.y[1], z=sol.y[2], mode='lines', line=dict(color='#00ffff', width=4), name='Rocket Path'))
    fig.update_layout(
        paper_bgcolor='black', plot_bgcolor='black', margin=dict(l=0, r=0, b=0, t=0),
        scene=dict(
            xaxis=dict(gridcolor='#333', title='X (km)', range=[-2e8, 2e8]),
            yaxis=dict(gridcolor='#333', title='Y (km)', range=[-2e8, 2e8]),
            zaxis=dict(gridcolor='#333', title='Z (km)', range=[-5e7, 5e7]),
            aspectmode='manual',
            aspectratio=dict(x=1, y=1, z=0.3)
        ),
        legend=dict(font=dict(color='white'), orientation='h', y=0.05)
    )
    f_idx = -1
    v_final = np.sqrt(sol.y[3][f_idx]**2 + sol.y[4][f_idx]**2 + sol.y[5][f_idx]**2)
    r_earth_rel = np.linalg.norm(np.array([sol.y[0][f_idx], sol.y[1][f_idx], sol.y[2][f_idx]]) - planet_positions['Earth'])
    alt_final = r_earth_rel - EARTH_R
    hud_content = [
        html.P(f"Dynamic 'Relative Time (T+): 2000.000 s"),
        html.P(f"Current Velocity: {v_final:.4f} km/s"),
        html.P(f"Current Altitude: {alt_final:.2f} km"),
        html.P(f"Current Position (X,Y,Z km relative to Sun):"),
        html.P(f"  X: {sol.y[0][f_idx]:.2f}"),
        html.P(f"  Y: {sol.y[1][f_idx]:.2f}"),
        html.P(f"  Z: {sol.y[2][f_idx]:.2f}"),
        html.P(f"Primary Gravity Influencer: {'Earth' if r_earth_rel < 1000000 else 'Sun'}", style={'color': '#ffcc00', 'fontWeight': 'bold'})
    ]
    table_content = html.Table(style={'width': '100%', 'fontSize': '11px', 'fontFamily': 'monospace', 'borderCollapse': 'collapse'}, children=[
        html.Thead(html.Tr([html.Th("Planet"), html.Th("X (km)"), html.Th("Y (km)"), html.Th("Z (km)變動")])),
        html.Tbody([
            html.Tr([html.Td(p), html.Td(f"{pos[0]:,.0f}"), html.Td(f"{pos[1]:,.0f}"), html.Td(f"{pos[2]:,.0f}")], style={'borderBottom': '1px solid #333'})
            for p, pos in planet_positions.items()
        ])
    ])
    return fig, hud_content, table_content

if __name__ == '__main__':
    app.run_server(debug=True)