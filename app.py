"""
Streamlit web application for Voting with Artificial Delegates simulation.
Beautiful, interactive dashboard showcasing the research.
"""

import streamlit as st
import numpy as np
import pandas as pd
from simulator import SimulationRunner, SimulationConfig
from src.visualizations import (
    plot_voter_simplex,
    plot_metric_boxplots,
    plot_quota_compliance,
    plot_parameter_sensitivity,
    plot_preferences_heatmap,
    plot_satisfaction_timeline
)

# Page configuration
st.set_page_config(
    page_title="Voting with Artificial Delegates",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful styling
st.markdown("""
<style>
    .main {
        background-color: #f5f7fa;
    }
    
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        margin: 10px 0;
    }
    
    h1 {
        color: #1f77b4;
        font-weight: bold;
        margin-bottom: 20px;
    }
    
    h2 {
        color: #ff7f0e;
        border-bottom: 2px solid #ff7f0e;
        padding-bottom: 10px;
    }
    
    .stTabs [data-baseweb="tab-list"] button {
        background-color: #e8eef2;
        color: #1f77b4;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.title("🗳️ Voting with Artificial Delegates")
st.markdown("""
**Research Paper Simulation** | Explores how Artificial Delegates resolve voting absenteeism issues
""")

# Sidebar for configuration
st.sidebar.title("⚙️ Configuration")

st.sidebar.markdown("### Simulation Parameters")
num_rounds = st.sidebar.slider("Number of Voting Rounds", 10, 100, 50, step=10)
num_voters = st.sidebar.slider("Number of Voters", 10, 50, 20, step=5)
num_minority = st.sidebar.slider("Minority Group Size", 1, 15, 6, step=1)
num_alternatives = st.sidebar.slider("Alternatives per Round", 3, 10, 5, step=1)
absenteeism_rate = st.sidebar.slider("Absenteeism Rate", 0.0, 0.5, 0.3, step=0.05)
cluster_density = st.sidebar.slider("Cluster Density", 0.1, 1.0, 0.5, step=0.1)

# Citation / Paper link in sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("**Paper:** [Artificial Delegates for Fair Voting](https://dl.acm.org/doi/10.1145/3715928.3737482)")
st.sidebar.markdown("Please cite the paper when using results from this project.")

# Create config
config = SimulationConfig(
    num_rounds=num_rounds,
    num_voters=num_voters,
    num_majority=num_voters - num_minority,
    num_minority=num_minority,
    num_alternatives=num_alternatives,
    absenteeism_rate=absenteeism_rate,
    cluster_density=cluster_density
)

# Run simulation button
st.sidebar.markdown("---")
if st.sidebar.button("🚀 Run Simulation", key="run_btn", width='stretch'):
    with st.spinner("Running simulation... This may take a moment ⏳"):
        runner = SimulationRunner(config)
        full_results = runner.run_all()
        st.session_state.results = full_results
        st.success("✅ Simulation completed!")

# Check if simulation has been run
if 'results' not in st.session_state:
    st.info("👈 Click the **Run Simulation** button to start the analysis")
    st.markdown("""
    ### What This App Does:
    
    This interactive simulation demonstrates:
    1. **Voter Preference Modeling** - Realistic voter preferences with majority/minority groups
    2. **Three Participation Modes** - Full turnout, partial turnout (absenteeism), and delegated voting
    3. **Four Voting Rules** - Approval, Phragmén, Consensus, and Quota-based voting
    4. **Artificial Delegates** - AI agents that learn voter preferences and vote on their behalf
    
    ### Key Features:
    - 📊 **Real-time Visualization** of voter preferences and outcomes
    - 📈 **Fairness Metrics** including Gini coefficient and dry spells
    - 🎯 **Quota Compliance** tracking for proportional representation
    - 🔄 **Overlap Analysis** comparing delegation effectiveness
    """)
else:
    results = st.session_state.results
    simulation_data = results['simulation_data']
    voter_prefs = simulation_data['voter_preferences']
    group_assignments = simulation_data['group_assignments']
    majority_centroid = simulation_data['majority_centroid']
    minority_centroid = simulation_data['minority_centroid']
    
    # Create tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Voter Preferences",
        "📈 Fairness Metrics",
        "✅ Quota Compliance",
        "🎯 Overlap Analysis",
        "📋 Summary Statistics"
    ])
    
    # Tab 1: Voter Preferences + Story
    with tab1:
        st.markdown("## Story — What the simulation revealed")

        # Compute headline statistics for the narrative
        full_avg_dry = results['results']['full_turnout']['avg_dry_spell']
        partial_avg_dry = results['results']['partial_turnout']['avg_dry_spell']
        delegated_avg_dry = results['results']['delegated_turnout']['avg_dry_spell']

        gini_full = results['results']['full_turnout']['gini']
        gini_partial = results['results']['partial_turnout']['gini']
        gini_delegated = results['results']['delegated_turnout']['gini']

        # Overlap summary
        overlaps = results['overlaps']
        best_rule = max(overlaps.keys(), key=lambda r: overlaps[r]['average'])
        best_rule_overlap = overlaps[best_rule]['average']

        avg_gini_all = np.mean([gini_full, gini_partial, gini_delegated])

        # Headline summary card
        st.markdown(f"**Quick Summary:** Under the chosen configuration, average dry spell — Full: **{full_avg_dry:.2f}**, Partial: **{partial_avg_dry:.2f}**, Delegated: **{delegated_avg_dry:.2f}**. Average Gini across modes: **{avg_gini_all:.3f}**. Best delegation overlap achieved by **{best_rule}** ({best_rule_overlap:.1%}).")

        st.markdown("---")

        # Create two-column visual section: simplex and satisfaction timeline
        col1, col2 = st.columns([1, 1])

        with col1:
            st.markdown("### 3D Preference Simplex")
            try:
                if voter_prefs is not None and voter_prefs.shape[0] > 0:
                    simplex_fig = plot_voter_simplex(voter_prefs, group_assignments, majority_centroid, minority_centroid)
                    st.plotly_chart(simplex_fig, width='stretch')
                else:
                    st.error("❌ Invalid voter preferences data for simplex plot.")
            except (ValueError, IndexError) as e:
                st.error(f"❌ Error plotting voter simplex: {str(e)}. This may indicate incompatible data shapes.")
            except Exception as e:
                st.error(f"❌ Unexpected error in simplex plot: {str(e)}")

        with col2:
            st.markdown(f"### Satisfaction Timeline — `{best_rule}` (Full Turnout)")
            try:
                # Defensive checks: verify outcomes exist and are complete
                outcomes_dict = results['results']['full_turnout'].get('outcomes', {})
                if not outcomes_dict:
                    st.warning("⚠️ Outcomes data not available. Skipping satisfaction timeline.")
                else:
                    chosen_outcomes = outcomes_dict.get(best_rule, [])
                    num_rounds_config = config.num_rounds
                    
                    # Verify chosen_outcomes has full length
                    if not chosen_outcomes or len(chosen_outcomes) < num_rounds_config:
                        # Try fallback rules
                        fallback_rules = ['Approval', 'Phragmén', 'Consensus', 'Quota']
                        for fallback_rule in fallback_rules:
                            if fallback_rule != best_rule:
                                fallback_outcomes = outcomes_dict.get(fallback_rule, [])
                                if fallback_outcomes and len(fallback_outcomes) >= num_rounds_config:
                                    chosen_outcomes = fallback_outcomes
                                    st.info(f"ℹ️ Using fallback rule: {fallback_rule}")
                                    break
                    
                    if chosen_outcomes and len(chosen_outcomes) >= num_rounds_config:
                        # Validate array shapes before plotting
                        if simulation_data['rounds'] and len(simulation_data['rounds']) >= num_rounds_config:
                            sat_history = np.zeros((config.num_voters, num_rounds_config), dtype=int)
                            for rid in range(num_rounds_config):
                                alt = chosen_outcomes[rid]
                                approvals = simulation_data['rounds'][rid]['participation_full']
                                # Validate indexing
                                if isinstance(alt, (int, np.integer)) and 0 <= alt < approvals.shape[1]:
                                    sat_history[:, rid] = approvals[:, alt]
                            
                            st.plotly_chart(plot_satisfaction_timeline(sat_history, group_assignments), width='stretch')
                        else:
                            st.warning("⚠️ Incomplete round data. Skipping satisfaction timeline.")
                    else:
                        st.warning("⚠️ No valid outcomes available for timeline visualization.")
            except (IndexError, ValueError, KeyError) as e:
                st.error(f"⚠️ Error constructing satisfaction timeline: {str(e)}. Skipping this visualization.")
            except Exception as e:
                st.error(f"⚠️ Unexpected error in satisfaction timeline: {str(e)}")

        st.markdown("---")

        # Narrative text with embedded numbers and a small bar chart comparing dry spells
        st.markdown("### Narrative")
        st.markdown(
            f"In this run, the Delegated turnout reduced the average dry spell from **{partial_avg_dry:.2f}** (partial) to **{delegated_avg_dry:.2f}**, approaching the Full Turnout level of **{full_avg_dry:.2f}**.\n\n"
            f"The voting rule with the highest agreement between delegated and real voters was **{best_rule}** with an average overlap of **{best_rule_overlap:.1%}**. The experiments show that AI delegates can recover a large fraction of the original outcomes even when many voters are absent."
        )

        # Small comparative bar chart for dry spells
        try:
            import plotly.graph_objects as go
            if all(isinstance(v, (int, float, np.number)) for v in [full_avg_dry, partial_avg_dry, delegated_avg_dry]):
                bar_fig = go.Figure(data=[go.Bar(x=['Full', 'Partial', 'Delegated'], y=[full_avg_dry, partial_avg_dry, delegated_avg_dry], marker_color=['#1f77b4','#ff7f0e','#2ca02c'])])
                bar_fig.update_layout(title='Average Longest Dry Spell by Participation Mode', yaxis_title='Rounds')
                st.plotly_chart(bar_fig, width='stretch')
            else:
                st.error("❌ Invalid dry spell values for bar chart.")
        except (ValueError, TypeError) as e:
            st.error(f"❌ Error creating dry spell comparison chart: {str(e)}")
        except Exception as e:
            st.error(f"❌ Unexpected error in bar chart: {str(e)}")

        st.markdown("---")

        # Preference heatmap and group stats below
        st.markdown("### Preference Heatmap & Group Statistics")
        col1, col2 = st.columns([2, 1])
        with col1:
            try:
                heatmap_fig = plot_preferences_heatmap(voter_prefs, group_assignments)
                st.plotly_chart(heatmap_fig, width='stretch')
            except (ValueError, IndexError) as e:
                st.error(f"❌ Error plotting preference heatmap: {str(e)}.")
            except Exception as e:
                st.error(f"❌ Unexpected error in heatmap: {str(e)}")
        with col2:
            majority_mask = group_assignments == 0
            minority_mask = group_assignments == 1
            st.metric("Majority Voters", int(np.sum(majority_mask)))
            st.metric("Minority Voters", int(np.sum(minority_mask)))
            st.metric("Best Delegation Rule", f"{best_rule} ({best_rule_overlap:.1%})")
    
    # Tab 2: Fairness Metrics
    with tab2:
        st.markdown("## Fairness Metrics Comparison")
        
        # Prepare metrics data
        metrics_data = {}
        for mode_name, mode_results in [('Full Turnout', results['results']['full_turnout']),
                                        ('Partial Turnout', results['results']['partial_turnout']),
                                        ('Delegated Turnout', results['results']['delegated_turnout'])]:
            for rule_name in ['Approval', 'Phragmén', 'Consensus', 'Quota']:
                if rule_name not in metrics_data:
                    metrics_data[rule_name] = {'dry_spell': {}, 'gini': {}}
                
                metrics_data[rule_name]['dry_spell'][mode_name.split()[0].lower()] = \
                    mode_results['avg_dry_spell']
                metrics_data[rule_name]['gini'][mode_name.split()[0].lower()] = \
                    mode_results['gini']
        
        # Display metrics comparison tables and plots
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Longest Dry Spell (Lower is Better)")
            dry_spell_df = pd.DataFrame({
                'Rule': list(metrics_data.keys()),
                'Full': [metrics_data[r]['dry_spell']['full'] for r in metrics_data.keys()],
                'Partial': [metrics_data[r]['dry_spell']['partial'] for r in metrics_data.keys()],
                'Delegated': [metrics_data[r]['dry_spell']['delegated'] for r in metrics_data.keys()]
            })
            st.dataframe(dry_spell_df.set_index('Rule'), width='stretch')
        
        with col2:
            st.markdown("### Gini Influence Coefficient (Lower is Better)")
            gini_df = pd.DataFrame({
                'Rule': list(metrics_data.keys()),
                'Full': [metrics_data[r]['gini']['full'] for r in metrics_data.keys()],
                'Partial': [metrics_data[r]['gini']['partial'] for r in metrics_data.keys()],
                'Delegated': [metrics_data[r]['gini']['delegated'] for r in metrics_data.keys()]
            })
            st.dataframe(gini_df.set_index('Rule'), width='stretch')

        # Add boxplot visualization for quick visual comparison
        st.markdown("### Visual Comparison")
        try:
            boxplot_fig = plot_metric_boxplots(metrics_data)
            st.plotly_chart(boxplot_fig, width='stretch')
        except (ValueError, IndexError, KeyError) as e:
            st.error(f"❌ Error plotting metric boxplots: {str(e)}. Please verify simulation results.")
        except Exception as e:
            st.error(f"❌ Unexpected error in boxplot visualization: {str(e)}")
        
        # Interpretation
        st.markdown("### 📝 Interpretation")
        st.info("""
        - **Longest Dry Spell**: Maximum consecutive rounds without voter satisfaction
        - **Gini Coefficient**: Inequality in voting influence (0=equal, 1=unequal)
        - Lower values = fairer outcomes
        """)
    
    # Tab 3: Quota Compliance
    with tab3:
        st.markdown("## Quota Compliance Analysis")
        
        # Create quota comparison table
        quota_data = {}
        for mode_name, mode_results in [('Full', results['results']['full_turnout']),
                                       ('Partial', results['results']['partial_turnout']),
                                       ('Delegated', results['results']['delegated_turnout'])]:
            for rule_name in ['Approval', 'Phragmén', 'Consensus', 'Quota']:
                if rule_name not in quota_data:
                    quota_data[rule_name] = {}
                
                compliance = mode_results['quota_compliance']
                # Store with lowercase key for plot_quota_compliance function
                quota_data[rule_name][mode_name.lower()] = compliance
        
        # Display as tables
        col1, col2, col3 = st.columns(3)
        
        modes = ['Full', 'Partial', 'Delegated']
        for col_idx, mode in enumerate(modes):
            cols = [col1, col2, col3]
            with cols[col_idx]:
                st.markdown(f"### {mode} Turnout")
                mode_data = []
                for rule_name in ['Approval', 'Phragmén', 'Consensus', 'Quota']:
                    compliance = quota_data[rule_name][mode.lower()]
                    mode_data.append({
                        'Rule': rule_name,
                        'LQNC': f"{compliance['LQNC']:.2%}",
                        'QC': f"{compliance['QC']:.2%}",
                        'UQNC': f"{compliance['UQNC']:.2%}"
                    })
                
                quota_df = pd.DataFrame(mode_data).set_index('Rule')
                st.dataframe(quota_df, width='stretch')

        # Add stacked bar chart for quota compliance
        st.markdown("### Quota Compliance Chart")
        try:
            quota_fig = plot_quota_compliance(quota_data)
            st.plotly_chart(quota_fig, width='stretch')
        except (ValueError, IndexError, KeyError) as e:
            st.error(f"❌ Error plotting quota compliance: {str(e)}. Check simulation results.")
        except Exception as e:
            st.error(f"❌ Unexpected error in quota compliance visualization: {str(e)}")
        
        # Legend
        st.markdown("### 📋 Quota Categories")
        st.markdown("""
        - **LQNC** (Lower Quota Non-Compliance): Voters treated unfairly (too few satisfactions)
        - **QC** (Quota Compliance): Voters receive fair representation
        - **UQNC** (Upper Quota Non-Compliance): Voters over-represented
        """)
    
    # Tab 4: Overlap Analysis
    with tab4:
        st.markdown("## Delegation Effectiveness - Overlap Analysis")
        
        overlaps = results['overlaps']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Overlap with Full Turnout Outcomes")
            overlap_full = pd.DataFrame({
                'Voting Rule': list(overlaps.keys()),
                'Overlap %': [f"{overlaps[rule]['with_full']:.1%}" for rule in overlaps.keys()]
            })
            st.dataframe(overlap_full.set_index('Voting Rule'), width='stretch')
        
        with col2:
            st.markdown("### Overlap with Partial Turnout Outcomes")
            overlap_partial = pd.DataFrame({
                'Voting Rule': list(overlaps.keys()),
                'Overlap %': [f"{overlaps[rule]['with_partial']:.1%}" for rule in overlaps.keys()]
            })
            st.dataframe(overlap_partial.set_index('Voting Rule'), width='stretch')
        
        # Key insight
        st.markdown("### 🔍 Key Insight")
        avg_overlap = np.mean([overlaps[rule]['average'] for rule in overlaps.keys()])
        st.metric("Average Overlap Across All Rules", f"{avg_overlap:.1%}")
        
        st.info(f"""
        **Interpretation**: An overlap of {avg_overlap:.1%} means that on average, 
        Artificial Delegates choose the same outcomes as regular voters {avg_overlap:.1%} of the time.
        This demonstrates the effectiveness of AI-based vote delegation.
        """)
    
    # Tab 5: Summary Statistics
    with tab5:
        st.markdown("## 📊 Summary Statistics")
        
        config_dict = vars(config)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Simulation Configuration")
            config_display = pd.DataFrame({
                'Parameter': list(config_dict.keys()),
                'Value': list(config_dict.values())
            })
            st.dataframe(config_display, width='stretch', hide_index=True)
        
        with col2:
            st.markdown("### Dataset Summary")
            summary_stats = {
                'Feature': [
                    'Total Voters',
                    'Voting Rounds',
                    'Feature Dimensions',
                    'Alternatives per Round',
                    'Absentee Voters per Round',
                    'Total Decisions'
                ],
                'Value': [
                    config.num_voters,
                    config.num_rounds,
                    config.feature_dim,
                    config.num_alternatives,
                    int(config.num_voters * config.absenteeism_rate),
                    config.num_rounds * config.num_alternatives
                ]
            }
            
            st.dataframe(pd.DataFrame(summary_stats), width='stretch', hide_index=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; font-size: 12px;'>
    🔬 <b>Artificial Delegates for Fair Voting</b> | Research Simulation Dashboard<br>
    Built with Streamlit | Visualization with Plotly | ML with NumPy & SciPy<br>
    Please cite: <a href='https://dl.acm.org/doi/10.1145/3715928.3737482'>Artificial Delegates for Fair Voting (DOI:10.1145/3715928.3737482)</a>
</div>
""", unsafe_allow_html=True)
