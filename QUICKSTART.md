"""
QUICK START GUIDE - Voting with Artificial Delegates
====================================================

This file explains how to get started with the application.
"""

# ============================================================================
# STEP 1: VERIFY INSTALLATION
# ============================================================================

print("""

🔍 VERIFICATION
═══════════════════════════════════════════════════════════════════

Run this command to verify everything is installed correctly:

    python3 verify.py

You should see: ✅ All checks passed!


# ============================================================================
# STEP 2: INSTALL ANY MISSING DEPENDENCIES
# ============================================================================

If some packages are missing, install them:

    pip install -r requirements.txt


# ============================================================================
# STEP 3: RUN THE APPLICATION
# ============================================================================

Start the web application:

    streamlit run app.py

Or use the convenience script:

    bash run.sh


# ============================================================================
# STEP 4: INTERACT WITH THE APP
# ============================================================================

Once the app opens in your browser:

1. LEFT SIDEBAR - Adjust parameters:
   ├─ Number of Voting Rounds (10-100)
   ├─ Number of Voters (10-50)
   ├─ Minority Group Size (1-15)
   ├─ Alternatives per Round (3-10)
   ├─ Absenteeism Rate (0-50%)
   └─ Cluster Density (0.1-1.0)

2. CLICK "🚀 Run Simulation" button

3. EXPLORE 5 TABS:
   ├─ 📊 Voter Preferences      → See preference distributions
   ├─ 📈 Fairness Metrics       → Compare voting rules
   ├─ ✅ Quota Compliance       → Track proportional representation
   ├─ 🎯 Overlap Analysis       → Measure delegation effectiveness
   └─ 📋 Summary Statistics     → View configuration & dataset info


# ============================================================================
# FILE STRUCTURE
# ============================================================================

AI_ReseachPaper_Code/
├── app.py                  ← Main Streamlit app (run this!)
├── simulator.py            ← Simulation orchestrator
├── verify.py               ← Run this to verify setup
├── run.sh                  ← Convenience launcher
├── requirements.txt        ← Python packages needed
│
├── src/
│   ├── simulation/
│   │   ├── data_generator.py       ✓ Voter data & Random Utility Model
│   │   └── environment.py          ✓ Voting environment
│   ├── voting_rules/
│   │   ├── approval.py             ✓ Approval Voting
│   │   ├── phragmen.py             ✓ Perpetual Phragmén
│   │   ├── consensus.py            ✓ Perpetual Consensus
│   │   └── quota.py                ✓ Perpetual Quota
│   ├── delegates/
│   │   └── delegate.py             ✓ AI Artificial Delegates
│   └── visualizations/
│       └── plots.py                ✓ Plotly visualizations


# ============================================================================
# KEY CONCEPTS
# ============================================================================

PARTICIPATION MODES:
├─ Full Turnout      → All voters participate
├─ Partial Turnout   → Some voters absent (absenteeism)
└─ Delegated Turnout → AI Delegates vote for absent voters

VOTING RULES:
├─ Approval          → Most approvals win (baseline)
├─ Phragmén          → Balance voter loads (fairness)
├─ Consensus         → Dynamic weights (rotation)
└─ Quota             → Meet fairness quotas (proportional)

METRICS:
├─ Longest Dry Spell       → Max rounds without satisfaction
├─ Gini Coefficient        → Inequality in influence
├─ Quota Compliance        → How many voters get fair representation
└─ Overlap                 → How well delegates match regular voters


# ============================================================================
# WHAT THE APP DOES
# ============================================================================

1. GENERATES VOTER PREFERENCES
   └─ Realistic preferences using Dirichlet distribution

2. SIMULATES 3 PARTICIPATION MODES
   ├─ Full voting
   ├─ With absenteeism
   └─ AI delegates replace absent voters

3. APPLIES 4 VOTING RULES
   └─ Compares fairness across all combinations

4. TRAINS AI DELEGATES
   └─ Machine learning (logistic regression) on voter behavior

5. CALCULATES METRICS
   ├─ Fairness measures
   ├─ Quota compliance
   ├─ Outcome overlap
   └─ Group statistics

6. VISUALIZES RESULTS
   ├─ 3D preference simplex
   ├─ Heatmaps and boxplots
   ├─ Satisfaction timelines
   └─ Interactive dashboards


# ============================================================================
# TROUBLESHOOTING
# ============================================================================

Q: Module not found error?
A: Run: pip install -r requirements.txt

Q: Streamlit won't start?
A: Check: python3 verify.py

Q: Simulation is slow?
A: Reduce num_rounds or num_voters in sidebar

Q: Port 8501 already in use?
A: streamlit run app.py --server.port=8502

Q: Need to see details?
A: Read: IMPLEMENTATION_GUIDE.md


# ============================================================================
# SAMPLE CONFIGURATIONS TO TRY
# ============================================================================

CONFIGURATION A: Small Quick Test
├─ Rounds: 10
├─ Voters: 10
├─ Absenteeism: 20%
└─ Fast! ⚡ (~30 seconds)

CONFIGURATION B: Default Balanced
├─ Rounds: 50
├─ Voters: 20
├─ Absenteeism: 30%
└─ Recommended for exploration (~2 minutes)

CONFIGURATION C: Large Scale Research
├─ Rounds: 100
├─ Voters: 40
├─ Absenteeism: 40%
└─ Thorough analysis (~5 minutes)

CONFIGURATION D: Polarized Voters
├─ Cluster Density: 0.2 (low)
├─ Minority: 4 voters
└─ See minority protection in action


# ============================================================================
# NEXT STEPS
# ============================================================================

1. ✅ Run verification:
      python3 verify.py

2. 🚀 Start the app:
      streamlit run app.py

3. 🧪 Run a small simulation first (10-20 rounds)

4. 📊 Explore different configurations

5. 📚 Read IMPLEMENTATION_GUIDE.md for deep dive

6. 📖 Check research paper (3715928.3737482.pdf)


═══════════════════════════════════════════════════════════════════
🎉 Ready to explore fair voting with AI? Let's go! 🎉
═══════════════════════════════════════════════════════════════════

Citation:

When using or quoting results from this project, please cite the original paper:

[Artificial Delegates for Fair Voting — DOI:10.1145/3715928.3737482](https://dl.acm.org/doi/10.1145/3715928.3737482)

""")
