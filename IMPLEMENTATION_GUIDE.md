# 🗳️ Voting with Artificial Delegates - Complete Implementation

A beautiful, interactive Python web application that simulates voting systems with Artificial Delegates to address voter absenteeism and ensure fair representation.

## 📋 Project Overview

This project implements a comprehensive research simulation based on a voting theory research paper. It demonstrates how Artificial Delegates (AI agents trained on voter preferences) can effectively represent absent voters and maintain fairness in collective decision-making.

### Key Components

1. **Data Generation Module** - Creates realistic voter preferences using Dirichlet distributions
2. **Voting Rules Engine** - Implements 4 perpetual voting rules for fair collective decisions
3. **Artificial Delegates** - ML-based agents that learn and predict voter preferences
4. **Visualization Dashboard** - Beautiful interactive Streamlit web interface
5. **Metrics System** - Tracks fairness metrics including Gini coefficient, quota compliance, and dry spells

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone/Navigate to the project directory:**
```bash
cd /Users/mihir/Documents/School/COEP/AI/AI_ReseachPaper_Code
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run the Streamlit app:**
```bash
streamlit run app.py
```

The app will open in your default browser at `http://localhost:8501`

## 📊 Application Features

### 1. **Voter Preference Analysis** (Tab 1)
- **3D Preference Simplex**: Visualizes voter preferences projected onto 3D space
- **Preference Heatmap**: Shows preference weights across all voters and dimensions
- **Group Statistics**: Displays majority/minority group breakdown

### 2. **Fairness Metrics** (Tab 2)
- **Longest Dry Spell**: Max consecutive rounds without voter satisfaction
- **Gini Influence Coefficient**: Measures inequality in voting influence
- Compares metrics across all 4 voting rules and 3 participation modes

### 3. **Quota Compliance** (Tab 3)
- **LQNC** (Lower Quota Non-Compliance): Unfairly treated voters
- **QC** (Quota Compliance): Fairly represented voters
- **UQNC** (Upper Quota Non-Compliance): Over-represented voters

### 4. **Overlap Analysis** (Tab 4)
- Measures how closely delegated outcomes match full/partial turnout
- Demonstrates AI delegation effectiveness
- Higher overlap = better delegation accuracy

### 5. **Summary Statistics** (Tab 5)
- Complete simulation configuration
- Dataset summary and statistics

## ⚙️ Configuration Options

Adjust these parameters in the sidebar:

| Parameter | Range | Default | Impact |
|-----------|-------|---------|--------|
| Voting Rounds | 10-100 | 50 | Number of decisions to simulate |
| Number of Voters | 10-50 | 20 | Total voter population |
| Minority Group Size | 1-15 | 6 | Size of minority population |
| Alternatives per Round | 3-10 | 5 | Options available per round |
| Absenteeism Rate | 0-50% | 30% | Fraction of voters absent |
| Cluster Density | 0.1-1.0 | 0.5 | Group preference cohesion |

## 🏗️ Project Structure

```
AI_ReseachPaper_Code/
├── app.py                          # Main Streamlit web application
├── simulator.py                    # Simulation orchestration engine
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── src/
│   ├── __init__.py
│   ├── simulation/
│   │   ├── __init__.py
│   │   ├── data_generator.py      # Data generation & Random Utility Model
│   │   └── environment.py          # Voting environment & metrics
│   │
│   ├── voting_rules/
│   │   ├── __init__.py
│   │   ├── approval.py            # Approval Voting (baseline)
│   │   ├── phragmen.py            # Perpetual Phragmén (load balancing)
│   │   ├── consensus.py           # Perpetual Consensus (dynamic weights)
│   │   └── quota.py               # Perpetual Quota (fairness quotas)
│   │
│   ├── delegates/
│   │   ├── __init__.py
│   │   └── delegate.py            # Artificial Delegate implementation
│   │
│   └── visualizations/
│       ├── __init__.py
│       └── plots.py               # Visualization functions (Plotly)
```

## 🔬 How It Works

### 1. **Simulation Initialization**
- Randomly sample voter preferences using Dirichlet distribution
- Split voters into majority (14/20) and minority (6/20) groups
- Generate alternatives as random feature vectors each round

### 2. **Three Participation Modes**

**Full Turnout Mode:**
- All voters participate normally
- Provides baseline fairness metrics

**Partial Turnout Mode (Absenteeism):**
- Random voters are absent each round
- Absent votes are treated as zero approvals
- Demonstrates impact of absenteeism

**Delegated Turnout Mode:**
- Artificial Delegates vote on behalf of absent voters
- Delegates trained using preference learning (logistic regression)
- Simulates how AI can maintain fairness during absenteeism

### 3. **Voting Rules**

**Approval Voting**
- Simple baseline: each alternative gets a point per approval
- Highest score wins

**Perpetual Phragmén**
- Maintains "voter load" (cumulative representations)
- Scores alternatives by approvers' total load
- Selects minimum-load alternative (fairest to approvers)

**Perpetual Consensus**
- Dynamic voter weights based on satisfaction history
- Selects alternative with highest weighted support
- Penalizes already-satisfied voters (encourages rotation)

**Perpetual Quota**
- Each voter has a fairness quota (expected satisfaction rate)
- Selects alternative maximizing positive quota deviations
- Ensures proportional satisfaction

### 4. **Artificial Delegate Training**

Each delegate learns a voter's preferences using:
- **Algorithm**: Maximum Likelihood Estimation (Logistic Regression)
- **Input**: Historical approval decisions and alternative features
- **Output**: Preference weight vector (5D)
- **Prediction**: Binary approval set for new alternatives

The delegate maximizes:
```
L(w) = Σ [y_i * log(σ(utility_i)) + (1-y_i) * log(1-σ(utility_i))]
```

Where:
- `w` = learned preference weights
- `σ` = sigmoid function
- `utility_i` = dot product of alternative features and preferences
- `y_i` = observed approval (0 or 1)

## 📈 Metrics & Analysis

### Fairness Metrics

**Longest Dry Spell**
- Maximum consecutive rounds without voter satisfaction
- Lower = fairer (voter doesn't feel ignored for too long)

**Gini Influence Coefficient**
- Measures inequality in how decisive voters are
- 0 = perfectly equal influence
- 1 = completely unequal influence

**Quota Compliance**
- Tracks what fraction of voters meet their fairness quotas
- May reveal which rules ensure proportional representation

**Overlap Analysis**
- % of rounds where delegate outcomes match full/partial turnout
- Higher overlap = more effective delegation

## 🎯 Key Findings

The simulation demonstrates:

1. **Artificial Delegates improve fairness** during absenteeism
2. **Different voting rules** have different fairness properties
3. **Minority protection**: Some rules protect minority groups better
4. **Consensus building**: Perpetual Consensus balances satisfaction
5. **Quota fairness**: Perpetual Quota achieves proportional representation

## 🛠️ Advanced Usage

### Running Simulations Programmatically

```python
from simulator import SimulationRunner, SimulationConfig

# Create custom configuration
config = SimulationConfig(
    num_rounds=100,
    num_voters=30,
    absenteeism_rate=0.4,
    cluster_density=0.7
)

# Run simulation
runner = SimulationRunner(config)
results = runner.run_all()

# Access results
full_turnout_outcomes = results['results']['full_turnout']['outcomes']
overlap_metrics = results['overlaps']
delegates = results['delegates']
```

### Modifying Simulation Parameters

Edit configuration in `simulator.py`:
```python
SimulationConfig(
    num_rounds=50,              # Voting rounds
    num_voters=20,              # Total voters
    num_majority=14,            # Majority group
    num_minority=6,             # Minority group
    num_alternatives=5,         # Options per round
    feature_dim=5,              # Preference dimensions
    cluster_density=0.5,        # Group cohesion (0-1)
    noise_scale=0.01,           # Voting noise (randomness)
    approval_threshold=0.5,     # Utility threshold for approval
    absenteeism_rate=0.3        # Fraction of absent voters
)
```

## 📦 Dependencies

- **streamlit** - Interactive web dashboard
- **plotly** - Beautiful interactive visualizations
- **numpy** - Numerical computations
- **pandas** - Data manipulation
- **scipy** - Scientific computing (optimization)
- **matplotlib** - Static plotting

## 🎨 Visualization Gallery

The app includes:
- 3D interactive voter preference simplex
- Heatmaps of preference distributions
- Fairness metric boxplots
- Quota compliance stacked bar charts
- Satisfaction timelines
- Comparison tables across rules and modes

## 📚 Implementation Details

### Data Generation (Random Utility Model)
```
For each voter:
  1. Sample group centroid ~ Dirichlet(0.2, ..., 0.2)
  2. Generate voter preferences:
     w_i = p * centroid + (1-p) * perturbation
     
For each alternative:
  1. Sample features ~ Uniform[0,1]^5
  2. For each voter, calculate:
     utility = dot(alternative, preference) + noise
  3. Approve if utility > threshold
```

### Delegate Training
```python
def train_delegate():
    maximize: Σ log P(approval | features, weights)
    subject to: sum(weights) = 1, weights >= 0
    method: L-BFGS optimization
```

## 📝 License

Academic Use - Research Paper Implementation

## 👥 Attribution

Implementation based on research paper on "Artificial Delegates for Fair Voting"

Citation
--------

Please cite the original research paper when using results or code from this repository:

[Artificial Delegates for Fair Voting — DOI:10.1145/3715928.3737482](https://dl.acm.org/doi/10.1145/3715928.3737482)

BibTeX:
```
@inproceedings{artificial-delegates-2024,
  title = {Artificial Delegates for Fair Voting},
  doi = {10.1145/3715928.3737482},
  url = {https://dl.acm.org/doi/10.1145/3715928.3737482}
}
```

---

## 🤝 Support

For questions or issues:
1. Check the code comments
2. Review the simulation.py orchestrator
3. Examine individual modules in src/

**Tip**: Start with small simulations (10-20 rounds) to debug, then increase scale.

---

**Last Updated**: May 2026 | **Version**: 1.0
