import numpy as np
from dataclasses import dataclass
from typing import Tuple, List


@dataclass
class SimulationConfig:
    """Configuration for the voting simulation"""
    num_rounds: int = 50
    num_voters: int = 20
    num_majority: int = 14
    num_minority: int = 6
    num_alternatives: int = 5
    feature_dim: int = 5
    cluster_density: float = 0.5
    noise_scale: float = 0.01
    approval_threshold: float = 0.5
    absenteeism_rate: float = 0.3


class DataGenerator:
    """Generates simulation data for voting experiments"""
    
    def __init__(self, config: SimulationConfig = None):
        self.config = config or SimulationConfig()
        np.random.seed(42)  # For reproducibility
        
    def dirichlet_sample(self, alpha: float = 0.2, size: int = 1) -> np.ndarray:
        """Sample from Dirichlet distribution"""
        alphas = np.full(self.config.feature_dim, alpha)
        return np.random.dirichlet(alphas, size)
    
    def generate_alternatives(self) -> np.ndarray:
        """Generate alternatives with random feature vectors"""
        return np.random.uniform(0, 1, (self.config.num_alternatives, self.config.feature_dim))
    
    def generate_voter_preferences(self) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate voter preference vectors for majority and minority groups.
        Returns:
            - voter_preferences: (num_voters, feature_dim)
            - group_assignments: (num_voters,) - 0 for majority, 1 for minority
        """
        voter_preferences = np.zeros((self.config.num_voters, self.config.feature_dim))
        group_assignments = np.zeros(self.config.num_voters, dtype=int)
        
        # Majority group
        majority_centroid = self.dirichlet_sample()[0]
        for i in range(self.config.num_majority):
            perturbation = np.random.normal(0, 1 - self.config.cluster_density, self.config.feature_dim)
            voter_pref = self.config.cluster_density * majority_centroid + (1 - self.config.cluster_density) * perturbation
            voter_preferences[i] = np.abs(voter_pref) / (np.sum(np.abs(voter_pref)) + 1e-10)
        
        # Minority group
        minority_centroid = self.dirichlet_sample()[0]
        for i in range(self.config.num_minority):
            perturbation = np.random.normal(0, 1 - self.config.cluster_density, self.config.feature_dim)
            voter_pref = self.config.cluster_density * minority_centroid + (1 - self.config.cluster_density) * perturbation
            voter_preferences[self.config.num_majority + i] = np.abs(voter_pref) / (np.sum(np.abs(voter_pref)) + 1e-10)
            group_assignments[self.config.num_majority + i] = 1
        
        return voter_preferences, group_assignments, majority_centroid, minority_centroid
    
    def calculate_utility(self, alternative: np.ndarray, preference: np.ndarray) -> float:
        """Calculate utility as dot product with noise"""
        base_utility = np.dot(alternative, preference)
        noise = np.random.normal(0, self.config.noise_scale)
        return base_utility + noise
    
    def generate_approval_sets(self, voter_preferences: np.ndarray, alternatives: np.ndarray) -> np.ndarray:
        """
        Generate approval sets for each voter.
        Returns:
            - approval_matrix: (num_voters, num_alternatives) - binary matrix
        """
        approval_matrix = np.zeros((self.config.num_voters, self.config.num_alternatives), dtype=int)
        
        for voter_id in range(self.config.num_voters):
            for alt_id in range(self.config.num_alternatives):
                utility = self.calculate_utility(alternatives[alt_id], voter_preferences[voter_id])
                if utility > self.config.approval_threshold:
                    approval_matrix[voter_id, alt_id] = 1
        
        return approval_matrix
    
    def generate_full_simulation(self) -> dict:
        """Generate a complete simulation dataset"""
        # Generate voter preferences
        voter_preferences, group_assignments, majority_centroid, minority_centroid = self.generate_voter_preferences()
        
        # Generate rounds
        simulation_data = {
            'rounds': [],
            'voter_preferences': voter_preferences,
            'group_assignments': group_assignments,
            'majority_centroid': majority_centroid,
            'minority_centroid': minority_centroid,
            'config': self.config
        }
        
        for round_id in range(self.config.num_rounds):
            alternatives = self.generate_alternatives()
            approval_sets = self.generate_approval_sets(voter_preferences, alternatives)
            
            simulation_data['rounds'].append({
                'round_id': round_id,
                'alternatives': alternatives,
                'approval_sets': approval_sets,
                'participation_full': approval_sets.copy(),
                'participation_partial': self._apply_absenteeism(approval_sets),
                'absent_voters': self._get_absent_voters()
            })
        
        return simulation_data
    
    def _apply_absenteeism(self, approval_sets: np.ndarray) -> np.ndarray:
        """Apply absenteeism to approval sets"""
        partial_approval = approval_sets.copy()
        num_absent = int(self.config.num_voters * self.config.absenteeism_rate)
        absent_indices = np.random.choice(self.config.num_voters, num_absent, replace=False)
        partial_approval[absent_indices] = 0
        return partial_approval
    
    def _get_absent_voters(self) -> List[int]:
        """Get list of absent voters for a round"""
        num_absent = int(self.config.num_voters * self.config.absenteeism_rate)
        return list(np.random.choice(self.config.num_voters, num_absent, replace=False))
