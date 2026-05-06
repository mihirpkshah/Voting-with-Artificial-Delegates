import numpy as np
from scipy.optimize import minimize
from typing import Tuple, List


class ArtificialDelegate:
    """
    Artificial Delegate: learns voter preferences and votes on their behalf when absent.
    Uses maximum likelihood estimation (logistic regression) to learn preference weights.
    """
    
    def __init__(self, voter_id: int, feature_dim: int, approval_threshold: float = 0.5):
        self.voter_id = voter_id
        self.feature_dim = feature_dim
        self.approval_threshold = approval_threshold
        
        # Learned preference weights (initialized uniformly)
        self.weights = np.ones(feature_dim) / feature_dim
        
        # Training history
        self.historical_approvals: List[Tuple[np.ndarray, np.ndarray]] = []  # List of (alternatives, approvals)
        self.is_trained = False
    
    def observe_approval_behavior(self, alternatives: np.ndarray, approval_set: np.ndarray):
        """
        Record voter's approval behavior for training
        
        Args:
            alternatives: (num_alternatives, feature_dim)
            approval_set: (num_alternatives,) binary vector of approvals
        """
        self.historical_approvals.append((alternatives.copy(), approval_set.copy()))
    
    def train(self, learning_rate: float = 0.01, max_iterations: int = 100):
        """
        Train the delegate using maximum likelihood estimation with simplex constraint
        Maximizes log-likelihood of observed approvals
        """
        if len(self.historical_approvals) < 2:
            # Not enough data to train
            self.is_trained = False
            return
        
        def negative_log_likelihood(weights):
            """Calculate negative log-likelihood (to minimize)"""
            # Ensure weights form a valid probability distribution
            w = np.abs(weights)
            w = w / (np.sum(w) + 1e-10)
            
            nll = 0
            for alternatives, approvals in self.historical_approvals:
                for alt_id, alternative in enumerate(alternatives):
                    # Calculate probability of approval
                    utility = np.dot(alternative, w)
                    prob_approve = 1.0 / (1.0 + np.exp(-utility))  # Sigmoid
                    
                    # Add to negative log-likelihood
                    if approvals[alt_id] == 1:
                        nll -= np.log(prob_approve + 1e-10)
                    else:
                        nll -= np.log(1 - prob_approve + 1e-10)
            
            return nll
        
        def simplex_constraint(weights):
            """Constraint: weights must be on simplex (sum to 1, all positive)"""
            return np.sum(np.maximum(weights, 0)) - 1
        
        # Optimize
        initial_weights = self.weights.copy()
        result = minimize(
            negative_log_likelihood,
            initial_weights,
            method='SLSQP',
            options={'maxiter': max_iterations, 'ftol': 1e-6}
        )
        
        # Update weights and normalize to simplex
        optimized_weights = np.abs(result.x)
        self.weights = optimized_weights / (np.sum(optimized_weights) + 1e-10)
        self.is_trained = True
    
    def predict_approval_set(self, alternatives: np.ndarray) -> np.ndarray:
        """
        Predict voter's approval set for given alternatives
        
        Args:
            alternatives: (num_alternatives, feature_dim)
        
        Returns:
            approval_set: (num_alternatives,) binary vector
        """
        if not self.is_trained and len(self.historical_approvals) < 1:
            # No training data: approve alternatives above average utility
            approvals = np.zeros(len(alternatives), dtype=int)
            utilities = np.array([np.dot(alt, self.weights) for alt in alternatives])
            average_utility = np.mean(utilities)
            approvals[utilities > average_utility] = 1
            return approvals
        
        approval_set = np.zeros(len(alternatives), dtype=int)
        
        for alt_id, alternative in enumerate(alternatives):
            # Calculate utility with learned weights
            utility = np.dot(alternative, self.weights)
            
            # Add small noise similar to original voting behavior
            noise = np.random.normal(0, 0.01)
            utility_with_noise = utility + noise
            
            # Approve if utility exceeds threshold
            if utility_with_noise > self.approval_threshold:
                approval_set[alt_id] = 1
        
        return approval_set
    
    def predict_approval_probability(self, alternatives: np.ndarray) -> np.ndarray:
        """
        Predict approval probabilities (for visualization)
        """
        probabilities = np.zeros(len(alternatives))
        
        for alt_id, alternative in enumerate(alternatives):
            utility = np.dot(alternative, self.weights)
            # Sigmoid probability
            probabilities[alt_id] = 1.0 / (1.0 + np.exp(-utility))
        
        return probabilities
    
    def get_learned_preferences(self) -> np.ndarray:
        """Return the learned preference weights"""
        return self.weights.copy()
    
    def reset(self):
        """Reset the delegate's learning"""
        self.weights = np.ones(self.feature_dim) / self.feature_dim
        self.historical_approvals = []
        self.is_trained = False
