import numpy as np
from typing import Tuple
from .approval import VotingRule


class PerpetuualConsensus(VotingRule):
    """
    Perpetual Consensus: assigns dynamic weights to voters based on satisfaction history.
    In every round:
      1. Assign weights to voters based on how satisfied they've been historically
      2. Select the alternative that maximizes total positive voter weight
      3. Penalize weights of satisfied voters (reduce their influence for next round)
    """
    
    def __init__(self, num_voters: int):
        self.num_voters = num_voters
        self.weights = np.ones(num_voters)  # Initial equal weights
        self.satisfaction_history = np.zeros(num_voters)
    
    def select_alternative(self, approval_sets: np.ndarray) -> Tuple[int, np.ndarray]:
        """
        Select alternative using Consensus rule with dynamic weighting
        """
        num_alternatives = approval_sets.shape[1]
        scores = np.zeros(num_alternatives)
        
        # Score each alternative by satisfied voters' weights
        for alt_id in range(num_alternatives):
            approvers = np.where(approval_sets[:, alt_id] == 1)[0]
            scores[alt_id] = np.sum(self.weights[approvers]) if len(approvers) > 0 else 0
        
        # Select alternative with highest weighted support
        selected_alt = np.argmax(scores)
        
        # Update satisfaction history and penalize satisfied voters
        satisfied = np.where(approval_sets[:, selected_alt] == 1)[0]
        for voter_id in satisfied:
            self.satisfaction_history[voter_id] += 1
            # Reduce weight of already satisfied voters (encourage rotation)
            self.weights[voter_id] *= 0.95
        
        # Increase weight of unsatisfied voters (give them more influence)
        unsatisfied = np.where(approval_sets[:, selected_alt] == 0)[0]
        for voter_id in unsatisfied:
            self.weights[voter_id] *= 1.05
        
        # Normalize weights
        self.weights = self.weights / np.mean(self.weights)
        
        return selected_alt, scores
    
    def reset(self):
        """Reset weights and satisfaction history"""
        self.weights = np.ones(self.num_voters)
        self.satisfaction_history = np.zeros(self.num_voters)
