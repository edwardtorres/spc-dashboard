"""
app.py
------
Interactive SPC dashboard built with Plotly Dash.

Displays X-bar and R control charts with Western Electric Rule
violation markers, a violations table, and a live Cp/Cpk
process capability report.

Adjust the USL/LSL inputs and click "Run Analysis" to recalculate
capability metrics in real time.

To run:
    python app.py
Then open: http://127.0.0.1:8050

Author: [Your Name]
Date:   May 2026
"""

import dash
from dash import dcc, html, Input, Output, State, dash_table
import plotly.graph_objects as go
import pandas as pd

# Pull in everything we built in previous phases
from src.spc_engine import (
    calculate_subgroup_stats,
    calculate_control_limits
)
from src.western_electric import check_all_rules
from src.capability import calculate_capability


# ============================================================
# Load and process the data ONCE at app startup
# ============================================================
df = pd.read_csv('data/process_data.csv', index_col='Subgroup')
stats = calculate_subgroup_stats(df)
limits = calculate_control_limits(stats, subgroup_size=5)

xbar_violations = check_all_rules(
    stats['x_bar'],
    limits['x_bar_bar'],
    limits['UCL_x'],
    limits['LCL_x']
)
r_violations = check_all_rules(
    stats['R'],
    limits['R_bar'],
    limits['UCL_r'],
    limits['LCL_r']
)


# ============================================================
# Chart builders — pure functions that return plotly figures
# ============================================================
def build_xbar_chart():
    """Build the X-bar control chart with violation markers."""
    fig = go.Figure()

    # The main data series
    fig.add_trace(go.Scatter(
        x=stats.index,
        y=stats['x_bar'],
        mode='lines+markers',
        name='Subgroup Mean',
        line=dict(color='steelblue', width=2),
        marker=dict(size=7)
    ))

    # Control limit and center lines
    fig.add_hline(y=limits['x_bar_bar'], line_color='green',
                  annotation_text=f"CL = {limits['x_bar_bar']:.2f}",
                  annotation_position="right")
    fig.add_hline(y=limits['UCL_x'], line_color='red', line_dash='dash',
                  annotation_text=f"UCL = {limits['UCL_x']:.2f}",
                  annotation_position="right")
    fig.add_hline(y=limits['LCL_x'], line_color='red', line_dash='dash',
                  annotation_text=f"LCL = {limits['LCL_x']:.2f}",
                  annotation_position="right")

    # Mark violations with red stars
    if xbar_violations:
        violation_x = [v['index'] for v in xbar_violations]
        violation_y = [v['value'] for v in xbar_violations]
        violation_text = [
            f"{v['rule']}: {v['description']}" for v in xbar_violations
        ]
        fig.add_trace(go.Scatter(
            x=violation_x,
            y=violation_y,
            mode='markers',
            name='Rule Violations',
            marker=dict(color='red', size=16, symbol='star'),
            text=violation_text,
            hoverinfo='text'
        ))

    fig.update_layout(
        title='X-bar Control Chart — Oxide Thickness (Å)',
        xaxis_title='Subgroup',
        yaxis_title='Subgroup Mean (Å)',
        height=400,
        hovermode='x unified'
    )
    return fig


def build_r_chart():
    """Build the R (range) control chart."""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=stats.index,
        y=stats['R'],
        mode='lines+markers',
        name='Subgroup Range',
        line=dict(color='darkorange', width=2),
        marker=dict(size=7)
    ))

    fig.add_hline(y=limits['R_bar'], line_color='green',
                  annotation_text=f"CL = {limits['R_bar']:.2f}",
                  annotation_position="right")
    fig.add_hline(y=limits['UCL_r'], line_color='red', line_dash='dash',
                  annotation_text=f"UCL = {limits['UCL_r']:.2f}",
                  annotation_position="right")

    if r_violations:
        violation_x = [v['index'] for v in r_violations]
        violation_y = [v['value'] for v in r_violations]
        fig.add_trace(go.Scatter(
            x=violation_x, y=violation_y,
            mode='markers', name='Rule Violations',
            marker=dict(color='red', size=16, symbol='star')
        ))

    fig.update_layout(
        title='R Control Chart — Within-Subgroup Variation (Å)',
        xaxis_title='Subgroup',
        yaxis_title='Subgroup Range (Å)',
        height=400,
        hovermode='x unified'
    )
    return fig


# ============================================================
# Dash app layout
# ============================================================
app = dash.Dash(__name__)
app.title = 'SPC Dashboard'

app.layout = html.Div(
    style={'fontFamily': 'Arial, sans-serif', 'padding': '24px',
           'maxWidth': '1200px', 'margin': '0 auto'},
    children=[
        html.H1('SPC Dashboard — Semiconductor Process Monitoring',
                style={'color': '#1a1a2e', 'marginBottom': '8px'}),
        html.P('Oxide Thickness Process — Target: 500 Å',
               style={'color': '#666', 'marginBottom': '24px'}),

        # Spec limit input panel
        html.Div(
            style={'backgroundColor': '#f4f4f8', 'padding': '16px',
                   'borderRadius': '8px', 'marginBottom': '24px'},
            children=[
                html.H3('Specification Limits',
                        style={'marginTop': '0'}),
                html.Div(style={'display': 'flex', 'gap': '16px',
                                'alignItems': 'center'}, children=[
                    html.Label('Upper Spec Limit (USL):'),
                    dcc.Input(id='usl-input', type='number',
                              value=510, step=0.5,
                              style={'width': '100px'}),
                    html.Label('Lower Spec Limit (LSL):'),
                    dcc.Input(id='lsl-input', type='number',
                              value=490, step=0.5,
                              style={'width': '100px'}),
                    html.Button('Recalculate', id='run-btn',
                                n_clicks=0,
                                style={'marginLeft': '16px',
                                       'padding': '8px 16px',
                                       'backgroundColor': '#1a1a2e',
                                       'color': 'white',
                                       'border': 'none',
                                       'borderRadius': '4px',
                                       'cursor': 'pointer'})
                ])
            ]
        ),

        # Control charts
        dcc.Graph(figure=build_xbar_chart()),
        dcc.Graph(figure=build_r_chart()),

        # Process capability report
        html.H3('Process Capability Report'),
        html.Div(id='capability-report',
                 style={'backgroundColor': '#f4f4f8',
                        'padding': '16px',
                        'borderRadius': '8px',
                        'marginBottom': '24px'}),

        # Violations table
        html.H3('Western Electric Rule Violations'),
        html.Div(id='violations-section')
    ]
)


# ============================================================
# Callbacks — make the UI interactive
# ============================================================
@app.callback(
    [Output('capability-report', 'children'),
     Output('violations-section', 'children')],
    [Input('run-btn', 'n_clicks')],
    [State('usl-input', 'value'),
     State('lsl-input', 'value')]
)
def update_capability_and_violations(n_clicks, usl, lsl):
    """
    Recalculate process capability when the user clicks Recalculate.
    Also (re)render the violations table.
    """
    cap = calculate_capability(
        x_bar_bar=limits['x_bar_bar'],
        R_bar=limits['R_bar'],
        d2=limits['d2'],
        usl=usl,
        lsl=lsl
    )

    # Build the capability report
    cpk_color = ('#2ca02c' if cap['Cpk'] >= 1.33 else
                 '#ff7f0e' if cap['Cpk'] >= 1.00 else '#d62728')
    capability_report = html.Div([
        html.Table([
            html.Tr([html.Td('Process mean:'),
                     html.Td(f"{limits['x_bar_bar']:.4f} Å")]),
            html.Tr([html.Td('Estimated sigma:'),
                     html.Td(f"{cap['sigma_est']:.4f} Å")]),
            html.Tr([html.Td('Cp (spread only):'),
                     html.Td(f"{cap['Cp']:.3f}")]),
            html.Tr([html.Td('Cpu / Cpl:'),
                     html.Td(f"{cap['Cpu']:.3f} / {cap['Cpl']:.3f}")]),
            html.Tr([html.Td('Cpk:',
                             style={'fontWeight': 'bold'}),
                     html.Td(f"{cap['Cpk']:.3f}",
                             style={'fontWeight': 'bold',
                                    'color': cpk_color,
                                    'fontSize': '20px'})]),
        ], style={'fontFamily': 'monospace'}),
        html.P(f"Assessment: {cap['interpretation']}",
               style={'fontWeight': 'bold', 'marginTop': '12px',
                      'color': cpk_color})
    ])

    # Build the violations table
    all_violations = (
        [{'Chart': 'X-bar', **v} for v in xbar_violations] +
        [{'Chart': 'R', **v} for v in r_violations]
    )

    if all_violations:
        table = dash_table.DataTable(
            data=[{
                'Chart':       v['Chart'],
                'Subgroup':    v['index'],
                'Rule':        v['rule'],
                'Value':       f"{v['value']:.3f}",
                'Description': v['description']
            } for v in all_violations],
            columns=[{'name': c, 'id': c} for c in
                     ['Chart', 'Subgroup', 'Rule', 'Value', 'Description']],
            style_cell={'textAlign': 'left', 'padding': '8px',
                        'fontFamily': 'monospace'},
            style_header={'backgroundColor': '#1a1a2e',
                          'color': 'white',
                          'fontWeight': 'bold'},
            style_data_conditional=[{
                'if': {'filter_query': '{Rule} = "Rule 1"'},
                'backgroundColor': '#ffe6e6'
            }]
        )
    else:
        table = html.P('No violations detected.',
                       style={'fontStyle': 'italic', 'color': '#666'})

    return capability_report, table


# ============================================================
# Run the app
# ============================================================
if __name__ == '__main__':
    app.run(debug=True)