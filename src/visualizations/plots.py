import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, List, Tuple


def plot_voter_simplex(voter_preferences: np.ndarray, group_assignments: np.ndarray, 
                       majority_centroid: np.ndarray, minority_centroid: np.ndarray) -> go.Figure:
    """
    Create 3D simplex visualization of voter preferences.
    Projects 5D preferences onto first 3 dimensions.
    """
    # Use first 3 dimensions for visualization
    voter_prefs_3d = voter_preferences[:, :3]
    majority_3d = majority_centroid[:3]
    minority_3d = minority_centroid[:3]
    
    fig = go.Figure()
    
    # Majority voters
    majority_mask = group_assignments == 0
    fig.add_trace(go.Scatter3d(
        x=voter_prefs_3d[majority_mask, 0],
        y=voter_prefs_3d[majority_mask, 1],
        z=voter_prefs_3d[majority_mask, 2],
        mode='markers',
        name='Majority Group',
        marker=dict(size=6, color='blue', opacity=0.6)
    ))
    
    # Minority voters
    minority_mask = group_assignments == 1
    fig.add_trace(go.Scatter3d(
        x=voter_prefs_3d[minority_mask, 0],
        y=voter_prefs_3d[minority_mask, 1],
        z=voter_prefs_3d[minority_mask, 2],
        mode='markers',
        name='Minority Group',
        marker=dict(size=6, color='red', opacity=0.6)
    ))
    
    # Majority centroid
    fig.add_trace(go.Scatter3d(
        x=[majority_3d[0]],
        y=[majority_3d[1]],
        z=[majority_3d[2]],
        mode='markers',
        name='Majority Centroid',
        marker=dict(size=12, color='darkblue', symbol='diamond')
    ))
    
    # Minority centroid
    fig.add_trace(go.Scatter3d(
        x=[minority_3d[0]],
        y=[minority_3d[1]],
        z=[minority_3d[2]],
        mode='markers',
        name='Minority Centroid',
        marker=dict(size=12, color='darkred', symbol='diamond')
    ))
    
    fig.update_layout(
        title='Voter Preference Simplex (First 3 Dimensions)',
        scene=dict(
            xaxis_title='Dimension 1',
            yaxis_title='Dimension 2',
            zaxis_title='Dimension 3'
        ),
        height=600,
        hovermode='closest'
    )
    
    return fig


def plot_metric_boxplots(metrics_data: Dict[str, Dict[str, List[float]]]) -> go.Figure:
    """
    Create boxplots comparing voting rules across participation modes.
    
    metrics_data format:
    {
        'rule_name': {
            'full': [...values...],
            'partial': [...values...],
            'delegated': [...values...]
        }
    }
    """
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Longest Dry Spell', 'Gini Influence Coefficient')
    )
    
    rules = list(metrics_data.keys())
    modes = ['full', 'partial', 'delegated']
    colors = {'full': 'blue', 'partial': 'orange', 'delegated': 'green'}
    
    # Dry Spell subplot
    for mode in modes:
        y_data = [metrics_data[rule]['dry_spell'][mode] for rule in rules]
        fig.add_trace(go.Box(y=y_data, name=mode, marker_color=colors[mode]),
                     row=1, col=1)
    
    # Gini Coefficient subplot
    for mode in modes:
        y_data = [metrics_data[rule]['gini'][mode] for rule in rules]
        fig.add_trace(go.Box(y=y_data, name=mode, marker_color=colors[mode], 
                            showlegend=False),
                     row=1, col=2)
    
    fig.update_xaxes(title_text="Voting Rule", row=1, col=1)
    fig.update_xaxes(title_text="Voting Rule", row=1, col=2)
    fig.update_yaxes(title_text="Dry Spell (rounds)", row=1, col=1)
    fig.update_yaxes(title_text="Gini Coefficient", row=1, col=2)
    
    fig.update_layout(height=500, title_text="Fairness Metrics by Voting Rule and Participation Mode")
    
    return fig


def plot_quota_compliance(quota_data: Dict[str, Dict[str, float]]) -> go.Figure:
    """
    Create stacked bar chart for quota compliance across rules and modes.
    
    quota_data format:
    {
        'rule_name': {
            'full': {'LQNC': ..., 'QC': ..., 'UQNC': ...},
            ...
        }
    }
    """
    rules = list(quota_data.keys())
    modes = ['full', 'partial', 'delegated']
    
    fig = make_subplots(
        rows=1, cols=3,
        subplot_titles=modes,
        specs=[[{'type': 'bar'}, {'type': 'bar'}, {'type': 'bar'}]]
    )
    
    colors = {'LQNC': '#ff7f0e', 'QC': '#2ca02c', 'UQNC': '#d62728'}
    
    for col_idx, mode in enumerate(modes, 1):
        lqnc = [quota_data[rule][mode]['LQNC'] for rule in rules]
        qc = [quota_data[rule][mode]['QC'] for rule in rules]
        uqnc = [quota_data[rule][mode]['UQNC'] for rule in rules]
        
        fig.add_trace(go.Bar(x=rules, y=lqnc, name='LQNC', marker_color=colors['LQNC'],
                            showlegend=(col_idx==1)), row=1, col=col_idx)
        fig.add_trace(go.Bar(x=rules, y=qc, name='QC', marker_color=colors['QC'],
                            showlegend=(col_idx==1)), row=1, col=col_idx)
        fig.add_trace(go.Bar(x=rules, y=uqnc, name='UQNC', marker_color=colors['UQNC'],
                            showlegend=(col_idx==1)), row=1, col=col_idx)
    
    fig.update_layout(barmode='stack', height=500, 
                     title_text="Quota Compliance by Mode")
    
    return fig


def plot_parameter_sensitivity(parameter_name: str, parameter_values: List[float],
                              metric_results: Dict[str, List[float]]) -> go.Figure:
    """
    Create line graph showing how metrics change with parameter variation.
    """
    fig = go.Figure()
    
    for metric_name, values in metric_results.items():
        fig.add_trace(go.Scatter(
            x=parameter_values,
            y=values,
            mode='lines+markers',
            name=metric_name
        ))
    
    fig.update_layout(
        title=f'Fairness Metrics vs {parameter_name}',
        xaxis_title=parameter_name,
        yaxis_title='Metric Value',
        height=500,
        hovermode='x unified'
    )
    
    return fig


def plot_preferences_heatmap(voter_preferences: np.ndarray, group_assignments: np.ndarray) -> go.Figure:
    """
    Create heatmap of voter preferences across dimensions.
    """
    # Sort by group for better visualization
    sorted_indices = np.argsort(group_assignments)
    sorted_prefs = voter_preferences[sorted_indices]
    
    fig = go.Figure(data=go.Heatmap(
        z=sorted_prefs,
        x=[f'Dim {i+1}' for i in range(voter_preferences.shape[1])],
        y=[f'Voter {i+1}' for i in range(len(voter_preferences))],
        colorscale='Viridis',
        colorbar=dict(title="Preference Weight")
    ))
    
    fig.update_layout(
        title='Voter Preference Weights Heatmap',
        xaxis_title='Preference Dimensions',
        yaxis_title='Voters (sorted by group)',
        height=600
    )
    
    return fig


def plot_satisfaction_timeline(satisfaction_history: np.ndarray, group_assignments: np.ndarray) -> go.Figure:
    """
    Create timeline of voter satisfaction across rounds.
    Aggregated by group.
    """
    majority_mask = group_assignments == 0
    minority_mask = group_assignments == 1
    
    num_rounds = satisfaction_history.shape[1]
    majority_satisfaction = np.mean(satisfaction_history[majority_mask], axis=0)
    minority_satisfaction = np.mean(satisfaction_history[minority_mask], axis=0)
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=list(range(num_rounds)),
        y=majority_satisfaction,
        mode='lines',
        name='Majority Group',
        line=dict(color='blue', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=list(range(num_rounds)),
        y=minority_satisfaction,
        mode='lines',
        name='Minority Group',
        line=dict(color='red', width=2)
    ))
    
    fig.update_layout(
        title='Voter Satisfaction Over Time by Group',
        xaxis_title='Round',
        yaxis_title='Satisfaction Rate',
        height=500,
        hovermode='x unified'
    )
    
    return fig
