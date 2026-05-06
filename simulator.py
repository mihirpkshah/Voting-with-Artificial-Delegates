"""
Main simulation runner that coordinates all components.
"""
import numpy as np
from typing import Dict, List, Tuple
from src.simulation import DataGenerator, VotingEnvironment, SimulationConfig
from src.voting_rules import ApprovalVoting, PerpetuualPhragmen, PerpetuualConsensus, PerpetuualQuota
from src.delegates import ArtificialDelegate


class SimulationRunner:
    """Orchestrates the complete voting simulation"""
    
    def __init__(self, config: SimulationConfig = None):
        self.config = config or SimulationConfig()
        self.data_generator = DataGenerator(self.config)
        self.simulation_data = None
        self.environment = None
        
        # Voting rules
        self.voting_rules = {
            'Approval': ApprovalVoting(),
            'Phragmén': PerpetuualPhragmen(self.config.num_voters),
            'Consensus': PerpetuualConsensus(self.config.num_voters),
            'Quota': PerpetuualQuota(self.config.num_voters)
        }
        
        # Artificial delegates (one per voter)
        self.delegates = [
            ArtificialDelegate(i, self.config.feature_dim) 
            for i in range(self.config.num_voters)
        ]
        
        # Results storage
        self.results = {
            'full_turnout': {},
            'partial_turnout': {},
            'delegated_turnout': {}
        }
    
    def initialize_simulation(self) -> dict:
        """Generate simulation data and initialize environment"""
        self.simulation_data = self.data_generator.generate_full_simulation()
        self.environment = VotingEnvironment(self.simulation_data)
        return self.simulation_data
    
    def run_full_turnout(self) -> Dict[str, List[int]]:
        """Run simulation with full voter turnout"""
        outcomes = {}
        metrics_by_rule = {'dry_spell': {}, 'gini': {}, 'quota': {}}
        
        for rule_name, rule in self.voting_rules.items():
            rule.reset()
            chosen_alternatives = []
            
            # IMPORTANT: Reset environment for each rule to get independent metrics
            environment = VotingEnvironment(self.simulation_data)
            
            for round_id in range(self.config.num_rounds):
                round_data = self.environment.get_round_data(round_id)
                approval_sets = round_data['participation_full']
                
                selected_alt, scores = rule.select_alternative(approval_sets)
                chosen_alternatives.append(selected_alt)
                environment.update_satisfaction_history(round_id, approval_sets, selected_alt)
            
            outcomes[rule_name] = chosen_alternatives
            
            # Calculate metrics for THIS RULE specifically
            dry_spells, avg_dry_spell = environment.calculate_dry_spell()
            gini = environment.calculate_gini_coefficient()
            quota_compliance = environment.calculate_quota_compliance()
            
            metrics_by_rule['dry_spell'][rule_name] = avg_dry_spell
            metrics_by_rule['gini'][rule_name] = gini
            metrics_by_rule['quota'][rule_name] = quota_compliance
        
        self.results['full_turnout'] = {
            'outcomes': outcomes,
            'metrics_by_rule': metrics_by_rule,
            'dry_spells': metrics_by_rule['dry_spell'],
            'avg_dry_spell': np.mean(list(metrics_by_rule['dry_spell'].values())),
            'gini': metrics_by_rule['gini'],
            'quota_compliance': metrics_by_rule['quota']
        }
        
        return outcomes
    
    def run_partial_turnout(self) -> Dict[str, List[int]]:
        """Run simulation with partial voter turnout (absenteeism)"""
        outcomes = {}
        metrics_by_rule = {'dry_spell': {}, 'gini': {}, 'quota': {}}
        
        # Reset delegates' learning history
        for delegate in self.delegates:
            delegate.reset()
        
        for rule_name, rule in self.voting_rules.items():
            rule.reset()
            chosen_alternatives = []
            
            # IMPORTANT: Reset environment for each rule to get independent metrics
            environment = VotingEnvironment(self.simulation_data)
            
            for round_id in range(self.config.num_rounds):
                round_data = self.environment.get_round_data(round_id)
                approval_sets = round_data['participation_partial']
                
                selected_alt, scores = rule.select_alternative(approval_sets)
                chosen_alternatives.append(selected_alt)
                
                # Train delegates on observed behavior
                full_approval = round_data['participation_full']
                for voter_id in range(self.config.num_voters):
                    if full_approval[voter_id].sum() > 0:  # Only if voter approved something
                        alternatives = round_data['alternatives']
                        self.delegates[voter_id].observe_approval_behavior(
                            alternatives, full_approval[voter_id]
                        )
                
                environment.update_satisfaction_history(round_id, approval_sets, selected_alt)
            
            outcomes[rule_name] = chosen_alternatives
            
            # Calculate metrics for THIS RULE specifically
            dry_spells, avg_dry_spell = environment.calculate_dry_spell()
            gini = environment.calculate_gini_coefficient()
            quota_compliance = environment.calculate_quota_compliance()
            
            metrics_by_rule['dry_spell'][rule_name] = avg_dry_spell
            metrics_by_rule['gini'][rule_name] = gini
            metrics_by_rule['quota'][rule_name] = quota_compliance
        
        self.results['partial_turnout'] = {
            'outcomes': outcomes,
            'metrics_by_rule': metrics_by_rule,
            'dry_spells': metrics_by_rule['dry_spell'],
            'avg_dry_spell': np.mean(list(metrics_by_rule['dry_spell'].values())),
            'gini': metrics_by_rule['gini'],
            'quota_compliance': metrics_by_rule['quota']
        }
        
        return outcomes
    
    def run_delegated_turnout(self) -> Dict[str, List[int]]:
        """Run simulation with Artificial Delegates for absent voters"""
        outcomes = {}
        absent_voters_history = []
        metrics_by_rule = {'dry_spell': {}, 'gini': {}, 'quota': {}}
        
        # Train delegates in first pass
        print("Training Artificial Delegates...")
        for _ in range(2):  # Two passes for better training
            for round_id in range(self.config.num_rounds):
                round_data = self.environment.get_round_data(round_id)
                full_approval = round_data['participation_full']
                alternatives = round_data['alternatives']
                
                for voter_id in range(self.config.num_voters):
                    if full_approval[voter_id].sum() > 0:
                        self.delegates[voter_id].observe_approval_behavior(
                            alternatives, full_approval[voter_id]
                        )
            
            # Train after first pass
            for delegate in self.delegates:
                if len(delegate.historical_approvals) > 2:
                    delegate.train()
        
        # Run simulation with trained delegates
        print("Running simulation with Artificial Delegates...")
        for rule_name, rule in self.voting_rules.items():
            rule.reset()
            chosen_alternatives = []
            
            # IMPORTANT: Reset environment for each rule to get independent metrics
            environment = VotingEnvironment(self.simulation_data)
            
            for round_id in range(self.config.num_rounds):
                round_data = self.environment.get_round_data(round_id)
                partial_approval = round_data['participation_partial']
                absent_voters = round_data['absent_voters']
                alternatives = round_data['alternatives']
                
                # Delegate votes for absent voters
                delegated_approval = partial_approval.copy()
                for voter_id in absent_voters:
                    delegated_approval[voter_id] = self.delegates[voter_id].predict_approval_set(alternatives)
                
                absent_voters_history.append(absent_voters.copy())
                
                selected_alt, scores = rule.select_alternative(delegated_approval)
                chosen_alternatives.append(selected_alt)
                environment.update_satisfaction_history(round_id, delegated_approval, selected_alt)
            
            outcomes[rule_name] = chosen_alternatives
            
            # Calculate metrics for THIS RULE specifically
            dry_spells, avg_dry_spell = environment.calculate_dry_spell()
            gini = environment.calculate_gini_coefficient()
            quota_compliance = environment.calculate_quota_compliance()
            
            metrics_by_rule['dry_spell'][rule_name] = avg_dry_spell
            metrics_by_rule['gini'][rule_name] = gini
            metrics_by_rule['quota'][rule_name] = quota_compliance
        
        self.results['delegated_turnout'] = {
            'outcomes': outcomes,
            'metrics_by_rule': metrics_by_rule,
            'dry_spells': metrics_by_rule['dry_spell'],
            'avg_dry_spell': np.mean(list(metrics_by_rule['dry_spell'].values())),
            'gini': metrics_by_rule['gini'],
            'quota_compliance': metrics_by_rule['quota'],
            'absent_voters_history': absent_voters_history
        }
        
        return outcomes
    
    def calculate_overlap(self) -> Dict[str, float]:
        """Calculate overlap between different participation modes"""
        full_outcomes = self.results['full_turnout']['outcomes']
        partial_outcomes = self.results['partial_turnout']['outcomes']
        delegated_outcomes = self.results['delegated_turnout']['outcomes']
        
        overlaps = {}
        for rule_name in self.voting_rules.keys():
            full_arr = np.array(full_outcomes[rule_name])
            partial_arr = np.array(partial_outcomes[rule_name])
            delegated_arr = np.array(delegated_outcomes[rule_name])
            
            overlap_full = np.mean(delegated_arr == full_arr)
            overlap_partial = np.mean(delegated_arr == partial_arr)
            
            overlaps[rule_name] = {
                'with_full': overlap_full,
                'with_partial': overlap_partial,
                'average': (overlap_full + overlap_partial) / 2
            }
        
        return overlaps
    
    def run_all(self) -> Dict:
        """Run complete simulation with all participation modes"""
        print("Initializing simulation...")
        self.initialize_simulation()
        
        print("Running Full Turnout...")
        self.run_full_turnout()
        
        # Reset environment for next mode
        self.environment = VotingEnvironment(self.simulation_data)
        
        print("Running Partial Turnout...")
        self.run_partial_turnout()
        
        # Reset environment for next mode
        self.environment = VotingEnvironment(self.simulation_data)
        
        print("Running Delegated Turnout...")
        self.run_delegated_turnout()
        
        print("Calculating overlaps...")
        overlaps = self.calculate_overlap()
        
        return {
            'results': self.results,
            'overlaps': overlaps,
            'simulation_data': self.simulation_data,
            'delegates': self.delegates
        }
