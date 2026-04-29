"""
Sobol Indices implementation for variance-based sensitivity analysis.

This module implements Sobol indices calculation for global sensitivity analysis,
including first-order, second-order, and total effects.
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from .base_gsa import BaseGSA
from SALib.sample import saltelli
from SALib.analyze import sobol


class SobolIndices(BaseGSA):
    """
    Sobol Indices implementation for variance-based sensitivity analysis.
    
    This class implements the Sobol method for calculating first-order,
    second-order, and total sensitivity indices.
    """
    
    def __init__(self, parameters: Dict[str, Dict], n_samples: int = 1000, 
                 calc_second_order: bool = True):
        """
        Initialize Sobol Indices analysis.
        
        Args:
            parameters: Dictionary defining parameter ranges and distributions
            n_samples: Number of samples to generate for analysis
            calc_second_order: Whether to calculate second-order effects
        """
        super().__init__(parameters, n_samples)
        self.calc_second_order = calc_second_order
        self.problem = self._create_salib_problem()
        
    def _create_salib_problem(self) -> Dict[str, Any]:
        """
        Create SALib problem definition from parameters.
        
        Returns:
            SALib problem dictionary
        """
        bounds = []
        names = []
        
        for param_name in self.parameter_names:
            param_config = self.parameters[param_name]
            bounds.append([param_config['min'], param_config['max']])
            names.append(param_name)
        
        problem = {
            'num_vars': self.n_parameters,
            'names': names,
            'bounds': bounds
        }
        
        return problem
    
    def generate_samples(self) -> np.ndarray:
        """
        Generate parameter samples using Saltelli sampling.
        
        Returns:
            Array of shape (n_samples, n_parameters) containing parameter values
        """
        # IMPORTANT: SALib expects the base sample size (N), and internally
        # generates N * (2D + 2) evaluations (or N * (D + 2) if not second order).
        samples = saltelli.sample(
            self.problem,
            self.n_samples,
            calc_second_order=self.calc_second_order
        )
        # Persist samples for downstream alignment/validation
        self.samples = samples
        return samples
    
    def analyze(self, model_outputs: np.ndarray, samples: np.ndarray = None) -> Dict[str, Any]:
        """
        Perform Sobol sensitivity analysis on model outputs.
        
        Args:
            model_outputs: Array of model outputs corresponding to samples
            samples: Array of parameter samples (if None, uses self.samples)
            
        Returns:
            Dictionary containing Sobol sensitivity indices
        """
        # Use provided samples or fall back to self.samples
        if samples is not None:
            analysis_samples = samples
        elif self.samples is not None:
            analysis_samples = self.samples
        else:
            raise ValueError("No samples provided for analysis")
        
        # Enforce complete Saltelli blocks. If any evaluation within a block is NaN,
        # drop the entire block to preserve estimator correctness.
        d = self.n_parameters
        group_size = (2 * d + 2) if self.calc_second_order else (d + 2)
        # Determine usable length as a whole number of groups
        usable_len = (len(model_outputs) // group_size) * group_size
        if usable_len == 0:
            raise ValueError("Insufficient model outputs for Sobol analysis")
        outputs_trimmed = model_outputs[:usable_len]
        outputs_matrix = outputs_trimmed.reshape((-1, group_size))
        # Drop any row (base replicate) containing NaN
        row_valid_mask = ~np.any(np.isnan(outputs_matrix), axis=1)
        outputs_matrix = outputs_matrix[row_valid_mask]
        if outputs_matrix.size == 0:
            raise ValueError("No complete Saltelli blocks available after removing NaNs")
        Y = outputs_matrix.reshape(-1)
        
        # Perform Sobol analysis
        try:
            sobol_results = sobol.analyze(
                self.problem, 
                Y, 
                calc_second_order=self.calc_second_order,
                print_to_console=False
            )
        except Exception as e:
            print(f"Error in Sobol analysis: {e}")
            # Return empty results if analysis fails
            return self._create_empty_results()
        
        # Sanitize indices into [0, 1] range due to sampling noise
        if 'S1' in sobol_results:
            sobol_results['S1'] = np.clip(sobol_results['S1'], 0.0, 1.0)
        if 'ST' in sobol_results:
            sobol_results['ST'] = np.clip(sobol_results['ST'], 0.0, 1.0)
        if self.calc_second_order and 'S2' in sobol_results:
            sobol_results['S2'] = np.clip(sobol_results['S2'], 0.0, 1.0)

        # Extract results
        results = {
            'method': 'Sobol Indices',
            'n_samples': len(Y),
            'n_parameters': self.n_parameters,
            'parameter_names': self.parameter_names,
            'first_order': {},
            'total_order': {},
            'second_order': {} if self.calc_second_order else None
        }
        
        # First-order effects (main effects)
        for i, param_name in enumerate(self.parameter_names):
            idx = float(sobol_results['S1'][i])
            conf = float(sobol_results['S1_conf'][i]) if 'S1_conf' in sobol_results else 0.0
            results['first_order'][param_name] = {
                'index': idx,
                'confidence_low': max(0.0, idx - conf),
                'confidence_high': min(1.0, idx + conf)
            }
        
        # Total effects
        for i, param_name in enumerate(self.parameter_names):
            idx = float(sobol_results['ST'][i])
            conf = float(sobol_results['ST_conf'][i]) if 'ST_conf' in sobol_results else 0.0
            results['total_order'][param_name] = {
                'index': idx,
                'confidence_low': max(0.0, idx - conf),
                'confidence_high': min(1.0, idx + conf)
            }
        
        # Second-order effects (interactions)
        if self.calc_second_order and 'S2' in sobol_results:
            results['second_order'] = {}
            for i in range(self.n_parameters):
                for j in range(i + 1, self.n_parameters):
                    param1 = self.parameter_names[i]
                    param2 = self.parameter_names[j]
                    interaction_name = f"{param1} x {param2}"
                    idx = float(sobol_results['S2'][i, j])
                    conf = float(sobol_results['S2_conf'][i, j]) if 'S2_conf' in sobol_results else 0.0
                    results['second_order'][interaction_name] = {
                        'index': idx,
                        'confidence_low': max(0.0, idx - conf),
                        'confidence_high': min(1.0, idx + conf)
                    }
        
        # Persist results for downstream consumers
        self.results = results
        return results
    
    def _create_empty_results(self) -> Dict[str, Any]:
        """Create empty results structure when analysis fails."""
        results = {
            'method': 'Sobol Indices',
            'n_samples': 0,
            'n_parameters': self.n_parameters,
            'parameter_names': self.parameter_names,
            'first_order': {},
            'total_order': {},
            'second_order': {} if self.calc_second_order else None
        }
        
        for param_name in self.parameter_names:
            results['first_order'][param_name] = {
                'index': 0.0,
                'confidence_low': 0.0,
                'confidence_high': 0.0
            }
            results['total_order'][param_name] = {
                'index': 0.0,
                'confidence_low': 0.0,
                'confidence_high': 0.0
            }
        
        return results
    
    def get_ranking(self, order_type: str = 'total') -> List[Tuple[str, float]]:
        """
        Get parameter ranking by sensitivity index.
        
        Args:
            order_type: 'first' or 'total' order effects
            
        Returns:
            List of (parameter_name, index_value) tuples sorted by sensitivity
        """
        if self.results is None:
            raise ValueError("No analysis results available. Run analysis first.")
        
        if order_type not in ['first', 'total']:
            raise ValueError("order_type must be 'first' or 'total'")
        
        order_key = f"{order_type}_order"
        ranking = []
        
        for param_name, data in self.results[order_key].items():
            ranking.append((param_name, data['index']))
        
        # Sort by index value (descending)
        ranking.sort(key=lambda x: x[1], reverse=True)
        
        return ranking
    
    def get_summary(self) -> str:
        """
        Get text summary of sensitivity analysis results.
        
        Returns:
            Formatted string summary
        """
        if self.results is None:
            return "No analysis results available."
        
        summary = f"Sobol Sensitivity Analysis Results\n"
        summary += f"Method: {self.results['method']}\n"
        summary += f"Number of samples: {self.results['n_samples']}\n"
        summary += f"Number of parameters: {self.results['n_parameters']}\n\n"
        
        # First-order effects
        summary += "First-order effects (main effects):\n"
        first_ranking = self.get_ranking('first')
        for i, (param_name, index) in enumerate(first_ranking):
            summary += f"  {i+1}. {param_name}: {index:.4f}\n"
        
        summary += "\nTotal effects:\n"
        total_ranking = self.get_ranking('total')
        for i, (param_name, index) in enumerate(total_ranking):
            summary += f"  {i+1}. {param_name}: {index:.4f}\n"
        
        return summary





