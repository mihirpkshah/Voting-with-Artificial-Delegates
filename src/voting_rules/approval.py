import numpy as np
from abc import ABC, abstractmethod
from typing import Tuple


class VotingRule(ABC):
    """Base class for voting rules"""
    
    @abstractmethod
    def select_alternative(self, approval_sets: np.ndarray) -> Tuple[int, np.ndarray]:
        """
        Select the winning alternative based on approval sets
        Returns:
            - selected_alt: index of winning alternative
            - scores: scores given to each alternative
        """
        pass
    
    @abstractmethod
    def reset(self):
        """Reset the voting rule state"""
        pass


class ApprovalVoting(VotingRule):
    """
    Approval Voting: selects the alternative with the most approvals.
    Baseline rule with no memory.
    """
    
    def __init__(self):
        pass
    
    def select_alternative(self, approval_sets: np.ndarray) -> Tuple[int, np.ndarray]:
        """
        Count approvals for each alternative
        """
        approval_counts = np.sum(approval_sets, axis=0)
        selected_alt = np.argmax(approval_counts)
        return selected_alt, approval_counts
    
    def reset(self):
        """Approval voting has no state to reset"""
        pass
