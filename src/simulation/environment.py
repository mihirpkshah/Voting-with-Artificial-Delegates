import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass, field


@dataclass
class RoundMetrics:
    """Metrics for a single round"""
    round_id: int
    participation_mode: str  # 'full', 'partial', 'delegated'
    chosen_alternative: int
    voter_satisfaction: np.ndarray = field(default_factory=np.array)
    approval_counts: np.ndarray = field(default_factory=np.array)


class VotingEnvironment:
    """Manages the voting environment across multiple rounds"""
    
    def __init__(self, simulation_data: dict):
        self.simulation_data = simulation_data
        self.rounds = simulation_data['rounds']
        self.num_voters = simulation_data['config'].num_voters
        self.num_rounds = simulation_data['config'].num_rounds
        
        # Tracking
        self.satisfaction_history = np.zeros((self.num_voters, self.num_rounds))
        self.load_history = np.zeros((self.num_voters, self.num_rounds))  # For Phragmén
        self.weight_history = np.ones((self.num_voters, self.num_rounds))  # For Consensus
        self.quota_balance = np.zeros((self.num_voters, self.num_rounds))  # For Quota rule
        
    def get_round_data(self, round_id: int) -> Dict:
        """Get data for a specific round"""
        return self.rounds[round_id]
    
    def evaluate_satisfaction(self, approval_sets: np.ndarray, chosen_alt: int) -> np.ndarray:
        """
        Evaluate voter satisfaction for chosen alternative
        Returns binary satisfaction vector
        """
        return approval_sets[:, chosen_alt]
    
    def update_satisfaction_history(self, round_id: int, approvals: np.ndarray, chosen_alt: int):
        """Update satisfaction history for a round"""
        satisfaction = self.evaluate_satisfaction(approvals, chosen_alt)
        self.satisfaction_history[:, round_id] = satisfaction
    
    def calculate_dry_spell(self) -> Tuple[np.ndarray, float]:
        """
        Calculate longest dry spell (consecutive rounds without satisfaction) per voter
        Returns:
            - dry_spells: (num_voters,) - max consecutive rounds without satisfaction
            - avg_dry_spell: average dry spell across voters
        """
        dry_spells = np.zeros(self.num_voters)
        
        for voter_id in range(self.num_voters):
            max_dry = 0
            current_dry = 0
            
            for round_id in range(self.num_rounds):
                if self.satisfaction_history[voter_id, round_id] == 0:
                    current_dry += 1
                    max_dry = max(max_dry, current_dry)
                else:
                    current_dry = 0
            
            dry_spells[voter_id] = max_dry
        
        return dry_spells, np.mean(dry_spells)
    
    def calculate_gini_coefficient(self) -> float:
        """
        Calculate Gini coefficient of influence across voters
        Measures inequality in how decisive voters were
        Returns:
            - gini: value between 0 and 1
        """
        # Count decisive votes per voter (how many times they agreed with the outcome)
        influence = np.sum(self.satisfaction_history, axis=1)
        
        if np.all(influence == 0):
            return 0
        
        # Gini coefficient calculation
        sorted_influence = np.sort(influence)
        n = len(sorted_influence)
        cumsum = np.cumsum(sorted_influence)
        return (2 * np.sum(np.arange(1, n + 1) * sorted_influence)) / (n * np.sum(sorted_influence)) - (n + 1) / n
    
    def calculate_quota_compliance(self, quota: float = 0.5) -> dict:
        """
        Calculate quota compliance metrics
        quota: expected fraction of rounds each voter should be satisfied
        """
        satisfaction_rate = np.sum(self.satisfaction_history, axis=1) / self.num_rounds
        theoretical_quota = quota
        
        lower_quota_non_compliance = np.sum(satisfaction_rate < theoretical_quota / 2) / self.num_voters
        quota_compliance = np.sum((satisfaction_rate >= theoretical_quota / 2) & (satisfaction_rate <= theoretical_quota)) / self.num_voters
        upper_quota_non_compliance = np.sum(satisfaction_rate > theoretical_quota) / self.num_voters
        
        return {
            'LQNC': lower_quota_non_compliance,  # Lower Quota Non-Compliance
            'QC': quota_compliance,               # Quota Compliance
            'UQNC': upper_quota_non_compliance    # Upper Quota Non-Compliance
        }
    
    def calculate_overlap(self, delegated_outcomes: List[int], full_outcomes: List[int], partial_outcomes: List[int]) -> dict:
        """
        Calculate overlap between delegated outcomes and full/partial turnout outcomes
        """
        delegated_arr = np.array(delegated_outcomes)
        full_arr = np.array(full_outcomes)
        partial_arr = np.array(partial_outcomes)
        
        overlap_with_full = np.mean(delegated_arr == full_arr)
        overlap_with_partial = np.mean(delegated_arr == partial_arr)
        
        return {
            'overlap_with_full': overlap_with_full,
            'overlap_with_partial': overlap_with_partial,
            'average_overlap': (overlap_with_full + overlap_with_partial) / 2
        }
