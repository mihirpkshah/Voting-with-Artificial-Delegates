import numpy as np
from typing import Tuple
from .approval import VotingRule


class PerpetuualPhragmen(VotingRule):
    """
    Perpetual Phragmén: evenly distributes voter load amongst approvers.
    Maintains a load for each voter that accumulates with their approvals.
    In every round:
      1. Score each alternative by the total load of voters approving it
      2. Select the alternative with minimum score
      3. Distribute load equally among voters who approved the chosen alternative
    """
    
    def __init__(self, num_voters: int):
        self.num_voters = num_voters
        self.voter_loads = np.zeros(num_voters)  # Load accumulated by each voter
    
    def select_alternative(self, approval_sets: np.ndarray) -> Tuple[int, np.ndarray]:
        """
        Select alternative using Phragmén rule with load balancing
        """
        num_alternatives = approval_sets.shape[1]
        scores = np.zeros(num_alternatives)
        
        # Score each alternative by load of approving voters
        for alt_id in range(num_alternatives):
            approvers = np.where(approval_sets[:, alt_id] == 1)[0]
            scores[alt_id] = np.sum(self.voter_loads[approvers]) if len(approvers) > 0 else 0
        
        # Select alternative with minimum load (fairest for approvers)
        selected_alt = np.argmin(scores)
        
        # Update loads: distribute 1 unit equally among voters who approved selected alternative
        approvers = np.where(approval_sets[:, selected_alt] == 1)[0]
        if len(approvers) > 0:
            load_increment = 1.0 / len(approvers)
            self.voter_loads[approvers] += load_increment
        
        return selected_alt, scores
    
    def reset(self):
        """Reset voter loads"""
        self.voter_loads = np.zeros(self.num_voters)
