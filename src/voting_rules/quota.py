import numpy as np
from typing import Tuple
from .approval import VotingRule


class PerpetuualQuota(VotingRule):
    """
    Perpetual Quota: selects alternatives that maximize satisfaction relative to voter quotas.
    Each voter has a theoretical quota (expected satisfaction rate) they should receive.
    In every round:
      1. Calculate each voter's quota balance (theoretical quota - actual satisfaction so far)
      2. Score alternatives by maximizing positive quota deviations
      3. Update satisfaction and quota balance
    """
    
    def __init__(self, num_voters: int, quota_target: float = 0.5):
        self.num_voters = num_voters
        self.quota_target = quota_target  # What fraction of rounds each voter should be satisfied
        self.round_count = 0
        self.satisfaction_count = np.zeros(num_voters)
        self.quota_balance = np.zeros(num_voters)
    
    def select_alternative(self, approval_sets: np.ndarray) -> Tuple[int, np.ndarray]:
        """
        Select alternative using Quota rule with fairness
        """
        num_alternatives = approval_sets.shape[1]
        scores = np.zeros(num_alternatives)
        
        # Update quota balance based on expected vs actual
        expected_satisfied = self.quota_target * (self.round_count + 1)
        self.quota_balance = expected_satisfied - self.satisfaction_count
        
        # Score each alternative by total positive quota deviation they'd provide
        for alt_id in range(num_alternatives):
            approvers = np.where(approval_sets[:, alt_id] == 1)[0]
            # Score: sum of positive quota balances of approvers
            scores[alt_id] = np.sum(np.maximum(self.quota_balance[approvers], 0))
        
        # Select alternative with highest quota score
        selected_alt = np.argmax(scores) if np.max(scores) > 0 else 0
        
        # Update satisfaction count
        satisfied = np.where(approval_sets[:, selected_alt] == 1)[0]
        self.satisfaction_count[satisfied] += 1
        
        # Increment round counter
        self.round_count += 1
        
        return selected_alt, scores
    
    def reset(self):
        """Reset quota tracking"""
        self.round_count = 0
        self.satisfaction_count = np.zeros(self.num_voters)
        self.quota_balance = np.zeros(self.num_voters)
