"""
Base class for Global Sensitivity Analysis methods.

This module provides the abstract base class that all GSA methods should inherit from.
"""

from abc import ABC, abstractmethod
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import pandas as pd


class BaseGSA(ABC):
    """
    Abstract base class for Global Sensitivity Analysis methods.
    
    This class defines the interface that all GSA methods must implement.
    """
    
    def __init__(self, parameters: Dict[str, Dict], n_samples: int = 1000):
        """
        Initialize the GSA method.
        
        Args:
            parameters: Dictionary defining parameter ranges and distributions
            n_samples: Number of samples to generate for analysis
        """
        self.parameters = parameters
        self.n_samples = n_samples
        self.parameter_names = list(parameters.keys())
        self.n_parameters = len(self.parameter_names)
        self.samples = None
        self.results = None
        
    @abstractmethod
    def generate_samples(self) -> np.ndarray:
        """
        Generate parameter samples for sensitivity analysis.
        
        Returns:
            Array of shape (n_samples, n_parameters) containing parameter values
        """
        pass
    
    @abstractmethod
    def analyze(self, model_outputs: np.ndarray) -> Dict[str, Any]:
        """
        Perform sensitivity analysis on model outputs.
        
        Args:
            model_outputs: Array of model outputs corresponding to samples
            
        Returns:
            Dictionary containing sensitivity analysis results
        """
        pass
    
    def run_analysis(self, model_function) -> Dict[str, Any]:
        """
        Run complete sensitivity analysis.
        
        Args:
            model_function: Function that takes parameter array and returns outputs
            
        Returns:
            Dictionary containing complete analysis results
        """
        # Generate samples
        self.samples = self.generate_samples()
        
        # Run model for all samples
        model_outputs = []
        for i, sample in enumerate(self.samples):
            try:
                output = model_function(sample)
                # Convert dictionary output to single value for analysis
                if isinstance(output, dict):
                    # Focus on Total GHG emissions (CO2e) as primary metric
                    if 'total_ghg_emissions_co2e' in output:
                        model_outputs.append(output['total_ghg_emissions_co2e'])
                    elif 'total_emissions' in output:
                        model_outputs.append(output['total_emissions'])
                    else:
                        model_outputs.append(list(output.values())[0])
                else:
                    model_outputs.append(output)
            except Exception as e:
                print(f"Error running model for sample {i}: {e}")
                model_outputs.append(np.nan)
        
        model_outputs = np.array(model_outputs)
        
        # Perform sensitivity analysis
        self.results = self.analyze(model_outputs)
        
        return self.results
    
    def get_parameter_ranges(self) -> List[Tuple[float, float]]:
        """
        Get parameter ranges as list of (min, max) tuples.
        
        Returns:
            List of parameter ranges
        """
        ranges = []
        for param_name in self.parameter_names:
            param_config = self.parameters[param_name]
            ranges.append((param_config['min'], param_config['max']))
        return ranges
    
    def get_parameter_distributions(self) -> List[str]:
        """
        Get parameter distribution types.
        
        Returns:
            List of distribution types for each parameter
        """
        distributions = []
        for param_name in self.parameter_names:
            param_config = self.parameters[param_name]
            distributions.append(param_config.get('distribution', 'uniform'))
        return distributions




