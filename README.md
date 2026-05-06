# 🗳️ Voting with Artificial Delegates - Research Paper Implementation

**A comprehensive Python web application simulating fair voting systems with AI-powered delegation**

Please cite the research paper associated with this project when using or referencing the code:

[Artificial Delegates for Fair Voting — DOI:10.1145/3715928.3737482](https://dl.acm.org/doi/10.1145/3715928.3737482)

Suggested BibTeX:
```
@inproceedings{artificial-delegates-2024,
   title = {Artificial Delegates for Fair Voting},
   doi = {10.1145/3715928.3737482},
   url = {https://dl.acm.org/doi/10.1145/3715928.3737482}
}
```

## ✨ Quick Start (3 Steps)

### 1️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 2️⃣ Run the Application
```bash
streamlit run app.py
```

### 3️⃣ Open in Browser
The app will automatically open at `http://localhost:8501`

**Or use the convenience script:**
```bash
bash run.sh
```

---

## 📋 Project Overview

This is a complete implementation of a research paper on voting systems that addresses voter absenteeism through Artificial Delegates—AI agents trained on voter preferences to vote on behalf of absent voters while maintaining fairness and proportional representation.

### Key Features

✅ **4 Perpetual Voting Rules** - Approval, Phragmén, Consensus, and Quota  
✅ **3 Participation Modes** - Full turnout, partial (absenteeism), and delegated voting  
✅ **Machine Learning Delegates** - Preference learning using logistic regression  
✅ **Beautiful Dashboard** - Interactive Streamlit web interface  
✅ **Comprehensive Metrics** - Fairness analysis, quota compliance, overlap metrics  
✅ **Rich Visualizations** - 3D preferences, heatmaps, boxplots, timelines  

---

## 🏗️ Project Structure

```
.
├── app.py                          # 🌐 Main Streamlit web application
├── simulator.py                    # ⚙️ Simulation orchestration engine
├── verify.py                       # ✅ Verification & testing script
├── run.sh                          # 🚀 Convenience launcher script
├── requirements.txt                # 📦 Python dependencies
├── IMPLEMENTATION_GUIDE.md         # 📚 Detailed documentation
│
├── src/
│   ├── simulation/                 # 📊 Data generation & environment
│   │   ├── data_generator.py       # Random Utility Model simulation
│   │   └── environment.py          # Voting environment & metrics
│   │
│   ├── voting_rules/               # 🗳️ Four voting mechanisms
│   │   ├── approval.py             # Simple approval voting
│   │   ├── phragmen.py             # Load-balancing voting
│   │   ├── consensus.py            # Dynamic weight consensus
│   │   └── quota.py                # Fairness quota-based voting
│   │
│   ├── delegates/                  # 🤖 AI preference learning
│   │   └── delegate.py             # Artificial Delegate implementation
│   │
│   └── visualizations/             # 📈 Dashboard visualizations
│       └── plots.py                # Interactive Plotly charts
```

---

## 🎯 How It Works

### The Three Voting Scenarios

```
┌─────────────────────────────────────────────────────────────┐
│ FULL TURNOUT                     PARTIAL TURNOUT            │
│ ─────────────────────            ──────────────              │
│ All voters participate   ────→   Some voters absent    │    │
│                                                         │    │
└─────────────────────────────────────────────────────────    │
                            DELEGATED TURNOUT               │
                            ────────────────────            │
                            AI Delegates vote for          │
                            absent voters                  │
                            (maintains fairness!)          │
```

### The Four Voting Rules

| Rule | How It Works | Fairness Property |
|------|------------|-------------------|
| **Approval** | Most approvals wins | Baseline (no memory) |
| **Phragmén** | Balances voter loads | Prevents overuse |
| **Consensus** | Dynamic voter weights | Rotates satisfaction |
| **Quota** | Meets fairness quotas | Proportional representation |

---

## 📊 Application Dashboard

The Streamlit app features 5 interactive tabs:

### 📍 Tab 1: Voter Preferences
- **3D Simplex** - Voter preference distribution
- **Heatmap** - Preference weights visualization
- **Group Statistics** - Majority/minority breakdown

### 📈 Tab 2: Fairness Metrics
- **Longest Dry Spell** - Max rounds without satisfaction
- **Gini Coefficient** - Inequality in voting influence
- **Comparisons** - Across all voting rules and modes

### ✅ Tab 3: Quota Compliance
- **LQNC** - Under-represented voters
- **QC** - Fairly represented voters  
- **UQNC** - Over-represented voters

### 🎯 Tab 4: Effectiveness
- **Overlap Analysis** - How well delegates match regular voters
- **Success Metrics** - AI delegation accuracy

### 📊 Tab 5: Summary
- **Configuration** - All simulation parameters
- **Dataset Statistics** - Data overview

---

## ⚙️ Configuration

Adjust these parameters in the sidebar:

```
Voting Rounds:       10-100   (default: 50)
Number of Voters:    10-50    (default: 20)
Minority Size:       1-15     (default: 6)
Alternatives:        3-10     (default: 5)
Absenteeism:         0-50%    (default: 30%)
Cluster Density:     0.1-1.0  (default: 0.5)
```

---

## 🔬 Implementation: Voter Preferences

The app uses the **Random Utility Model**:

```
1. Generate voter group centroids using Dirichlet(0.2, 0.2, 0.2, 0.2, 0.2)

2. For each voter:
   - Start with group centroid
   - Add random perturbation based on cluster_density
   - Normalize to form valid probability distribution

3. For each alternative:
   - Random feature vector ~ Uniform[0,1]^5
   - Vote if: dot(features, preferences) + noise > threshold
```

---

## 🤖 Artificial Delegates (Machine Learning)

Each delegate learns a voter's preferences using:

**Algorithm:** Maximum Likelihood Estimation (Logistic Regression)

**Training:**
```
Maximize: Σ log P(observed_approval | alternative_features, learned_weights)
Subject to: weights form a valid probability distribution (simplex constraint)

Method: L-BFGS optimization (scipy.optimize.minimize)
```

**Prediction:**
```
For new alternatives:
  1. Calculate utility = dot(alternative_features, learned_weights)
  2. Apply sigmoid: probability = 1 / (1 + exp(-utility))
  3. Approve if probability > threshold
```

---

## 📈 Metrics Explained

### Longest Dry Spell
**Definition:** Maximum consecutive rounds without voter satisfaction  
**Range:** 0 to num_rounds  
**Interpretation:** Lower is better (voter isn't ignored for too long)

### Gini Influence Coefficient
**Definition:** Inequality in how decisive voters are  
**Range:** 0 (equal) to 1 (completely unequal)  
**Interpretation:** Lower is fairer

### Quota Compliance
**LQNC:** Fraction of voters getting less than their fair share  
**QC:** Fraction of voters meeting their quota  
**UQNC:** Fraction of voters exceeding their quota

### Overlap
**Definition:** % of rounds where delegates match regular voters  
**Range:** 0% (completely different) to 100% (identical)  
**Interpretation:** Higher = better delegation accuracy

---

## 🚀 Running Programmatically

```python
from simulator import SimulationRunner, SimulationConfig

# Configure
config = SimulationConfig(
    num_rounds=50,
    num_voters=20,
    absenteeism_rate=0.3
)

# Run
runner = SimulationRunner(config)
results = runner.run_all()

# Access results
print(results['results']['full_turnout']['outcomes'])
print(results['overlaps'])
```

---

## 📦 Dependencies

- **streamlit** >= 1.28.0 - Web framework
- **plotly** >= 5.17.0 - Interactive visualizations
- **numpy** >= 1.24.0 - Numerical computing
- **pandas** >= 2.0.0 - Data manipulation
- **scipy** >= 1.10.0 - Scientific computing
- **matplotlib** >= 3.7.0 - Static plots

---

## ✅ Verification

Verify your setup is correct:

```bash
python3 verify.py
```

Expected output:
```
✅ All checks passed! You can now run:
   streamlit run app.py
```

---

## 🎯 Key Research Findings

The simulation demonstrates:

1. **Artificial Delegates Improve Fairness** - Delegates maintain fairness metrics during absenteeism better than zero-voting
2. **Different Rules Have Different Strengths** - Some rules protect minorities better, others ensure rotation
3. **Delegation Effectiveness** - High overlap between delegate and regular voter outcomes
4. **Quota Achievement** - Perpetual Quota rule best ensures proportional representation
5. **Dry Spell Reduction** - Delegates help prevent voters from experiencing long dissatisfaction streaks

---

## 📚 Further Reading

- See `IMPLEMENTATION_GUIDE.md` for detailed technical documentation
- PDF research paper in the project directory (3715928.3737482.pdf)
- Review individual module docstrings for implementation details

---

## 🛠️ Troubleshooting

**Issue:** "Module not found" error
```bash
pip install -r requirements.txt
python3 verify.py
```

**Issue:** Streamlit won't start
```bash
streamlit run app.py --logger.level=debug
```

**Issue:** Slow simulation
```python
# In app.py sidebar: reduce num_rounds or num_voters
```

---

## 📝 License

Academic research implementation | May 2026 | Version 1.0

---

**Ready to explore fair voting? Run `streamlit run app.py` and click "Run Simulation" in the sidebar! 🚀**