"""
Elementary Effects (Morris) method implementation for screening sensitivity analysis.

This module implements the Elementary Effects method for efficient screening
of influential parameters in high-dimensional problems.
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from .base_gsa import BaseGSA
from SALib.sample import morris
from SALib.analyze import morris as morris_analyze


class ElementaryEffects(BaseGSA):
    """
    Elementary Effects (Morris) method implementation for screening analysis.
    
    This class implements the Morris method for efficient screening of
    influential parameters in high-dimensional problems.
    """
    
    def __init__(self, parameters: Dict[str, Dict], n_samples: int = 1000, 
                 n_trajectories: int = 10, levels: int = 4):
        """
        Initialize Elementary Effects analysis.
        
        Args:
            parameters: Dictionary defining parameter ranges and distributions
            n_samples: Number of samples to generate for analysis
            n_trajectories: Number of Morris trajectories
            levels: Number of levels for Morris sampling
        """
        super().__init__(parameters, n_samples)
        self.n_trajectories = n_trajectories
        self.levels = levels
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
        Generate parameter samples using Morris sampling.
        
        Returns:
            Array of shape (n_samples, n_parameters) containing parameter values
        """
        # Generate Morris samples
        samples = morris.sample(
            self.problem, 
            self.n_trajectories, 
            num_levels=self.levels
        )
        
        return samples
    
    def analyze(self, model_outputs: np.ndarray, samples: np.ndarray = None) -> Dict[str, Any]:
        """
        Perform Elementary Effects analysis on model outputs.
        
        Args:
            model_outputs: Array of model outputs corresponding to samples
            samples: Array of parameter samples (if None, uses self.samples)
            
        Returns:
            Dictionary containing Elementary Effects analysis results
        """
        # Use provided samples or fall back to self.samples
        if samples is not None:
            analysis_samples = samples
        elif self.samples is not None:
            analysis_samples = self.samples
        else:
            raise ValueError("No samples provided for analysis")
        
        # Remove any NaN values
        valid_indices = ~np.isnan(model_outputs)
        valid_outputs = model_outputs[valid_indices]
        valid_samples = analysis_samples[valid_indices]
        
        if len(valid_outputs) == 0:
            raise ValueError("No valid model outputs found for analysis")
        
        # Perform Morris analysis
        try:
            morris_results = morris_analyze.analyze(
                self.problem,
                valid_samples,
                valid_outputs,
                print_to_console=False
            )
        except Exception as e:
            print(f"Error in Morris analysis: {e}")
            # Return empty results if analysis fails
            return self._create_empty_results()
        
        # Extract results
        results = {
            'method': 'Elementary Effects (Morris)',
            'n_samples': len(valid_outputs),
            'n_parameters': self.n_parameters,
            'n_trajectories': self.n_trajectories,
            'levels': self.levels,
            'parameter_names': self.parameter_names,
            'mu_star': {},
            'sigma': {},
            'mu': {}
        }
        
        # Extract mu_star (mean absolute elementary effects)
        for i, param_name in enumerate(self.parameter_names):
            results['mu_star'][param_name] = {
                'value': morris_results['mu_star'][i],
                'rank': i + 1
            }
        
        # Extract sigma (standard deviation of elementary effects)
        for i, param_name in enumerate(self.parameter_names):
            results['sigma'][param_name] = {
                'value': morris_results['sigma'][i],
                'rank': i + 1
            }
        
        # Extract mu (mean elementary effects)
        for i, param_name in enumerate(self.parameter_names):
            results['mu'][param_name] = {
                'value': morris_results['mu'][i],
                'rank': i + 1
            }
        
        # Calculate rankings
        self._calculate_rankings(results)
        
        return results
    
    def _calculate_rankings(self, results: Dict[str, Any]) -> None:
        """
        Calculate parameter rankings based on mu_star values.
        
        Args:
            results: Results dictionary to update with rankings
        """
        # Sort parameters by mu_star value (descending)
        mu_star_values = [(name, data['value']) for name, data in results['mu_star'].items()]
        mu_star_values.sort(key=lambda x: x[1], reverse=True)
        
        # Update rankings
        for rank, (param_name, _) in enumerate(mu_star_values, 1):
            results['mu_star'][param_name]['rank'] = rank
            results['sigma'][param_name]['rank'] = rank
            results['mu'][param_name]['rank'] = rank
    
    def _create_empty_results(self) -> Dict[str, Any]:
        """Create empty results structure when analysis fails."""
        results = {
            'method': 'Elementary Effects (Morris)',
            'n_samples': 0,
            'n_parameters': self.n_parameters,
            'n_trajectories': self.n_trajectories,
            'levels': self.levels,
            'parameter_names': self.parameter_names,
            'mu_star': {},
            'sigma': {},
            'mu': {}
        }
        
        for param_name in self.parameter_names:
            results['mu_star'][param_name] = {
                'value': 0.0,
                'rank': 1
            }
            results['sigma'][param_name] = {
                'value': 0.0,
                'rank': 1
            }
            results['mu'][param_name] = {
                'value': 0.0,
                'rank': 1
            }
        
        return results
    
    def get_ranking(self, metric: str = 'mu_star') -> List[Tuple[str, float]]:
        """
        Get parameter ranking by specified metric.
        
        Args:
            metric: 'mu_star', 'sigma', or 'mu'
            
        Returns:
            List of (parameter_name, metric_value) tuples sorted by metric
        """
        if self.results is None:
            raise ValueError("No analysis results available. Run analysis first.")
        
        if metric not in ['mu_star', 'sigma', 'mu']:
            raise ValueError("metric must be 'mu_star', 'sigma', or 'mu'")
        
        ranking = []
        
        for param_name, data in self.results[metric].items():
            ranking.append((param_name, data['value']))
        
        # Sort by metric value (descending)
        ranking.sort(key=lambda x: x[1], reverse=True)
        
        return ranking
    
    def get_influential_parameters(self, threshold: float = 0.1) -> List[str]:
        """
        Get list of parameters considered influential based on mu_star threshold.
        
        Args:
            threshold: Minimum mu_star value to consider parameter influential
            
        Returns:
            List of influential parameter names
        """
        if self.results is None:
            raise ValueError("No analysis results available. Run analysis first.")
        
        influential = []
        for param_name, data in self.results['mu_star'].items():
            if data['value'] >= threshold:
                influential.append(param_name)
        
        return influential
    
    def get_summary(self) -> str:
        """
        Get text summary of sensitivity analysis results.
        
        Returns:
            Formatted string summary
        """
        if self.results is None:
            return "No analysis results available."
        
        summary = f"Elementary Effects (Morris) Analysis Results\n"
        summary += f"Method: {self.results['method']}\n"
        summary += f"Number of samples: {self.results['n_samples']}\n"
        summary += f"Number of trajectories: {self.results['n_trajectories']}\n"
        summary += f"Number of levels: {self.results['levels']}\n"
        summary += f"Number of parameters: {self.results['n_parameters']}\n\n"
        
        # Mu_star ranking (most important for screening)
        summary += "Parameter ranking by mu_star (mean absolute elementary effects):\n"
        mu_star_ranking = self.get_ranking('mu_star')
        for i, (param_name, value) in enumerate(mu_star_ranking):
            summary += f"  {i+1}. {param_name}: {value:.4f}\n"
        
        # Influential parameters
        influential = self.get_influential_parameters()
        if influential:
            summary += f"\nInfluential parameters (mu_star >= 0.1): {', '.join(influential)}\n"
        else:
            summary += "\nNo parameters identified as highly influential (mu_star >= 0.1)\n"
        
        return summary




