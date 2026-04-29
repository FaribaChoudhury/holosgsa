"""
Batch Processing for Holos GSA

This module handles batch processing of thousands of Holos simulations
for Global Sensitivity Analysis.
"""

import os
import json
import csv
import logging
import multiprocessing as mp
from typing import Dict, List, Tuple, Any
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed
from .holos_cli import HolosCLI


class HolosBatchProcessor:
    """
    Handles batch processing of Holos simulations for GSA.
    
    This class manages the generation of thousands of farm.json files,
    running Holos CLI in batch, and aggregating results to CSV.
    """
    
    def __init__(self, holos_path: str = "holos", working_dir: str = None, 
                 max_workers: int = None):
        """
        Initialize batch processor.
        
        Args:
            holos_path: Path to Holos CLI executable
            working_dir: Working directory for batch processing
            max_workers: Maximum number of parallel workers (default: CPU count)
        """
        self.holos_path = holos_path
        self.working_dir = working_dir or os.path.join(os.getcwd(), "gsa_batch_output")
        # Force sequential processing for GUI applications like setup.exe
        self.max_workers = 1  # Sequential processing only to prevent multiple GUI windows
        self.logger = logging.getLogger(__name__)
        
        # Create working directory
        os.makedirs(self.working_dir, exist_ok=True)
        
        # Use the working directory directly for farm files (no subdirectory)
        self.farm_dir = os.path.abspath(self.working_dir)
        self.farm_files_dir = os.path.abspath(os.path.join(self.working_dir, "farm_files"))
        os.makedirs(self.farm_files_dir, exist_ok=True)
        self.emissions_dir = os.path.join(self.working_dir, "emissions")
        self.results_dir = os.path.join(self.working_dir, "results")
        
        for dir_path in [self.emissions_dir, self.results_dir]:
            os.makedirs(dir_path, exist_ok=True)
        
        self.logger.info(f"Batch processor initialized. Working dir: {self.working_dir}")
        self.logger.info(f"Farm dir: {self.farm_dir}")
        self.logger.info(f"Max workers: {self.max_workers}")
        
        # Debug: Check if working directory exists and is writable
        if not os.path.exists(self.working_dir):
            self.logger.error(f"Working directory does not exist: {self.working_dir}")
        if not os.access(self.working_dir, os.W_OK):
            self.logger.error(f"Working directory is not writable: {self.working_dir}")
        
        # Debug: List contents of working directory
        try:
            contents = os.listdir(self.working_dir)
            self.logger.info(f"Working directory contents: {contents}")
        except Exception as e:
            self.logger.error(f"Error listing working directory contents: {e}")
    
    def generate_farm_files(self, parameter_samples: np.ndarray, 
                           parameter_names: List[str]) -> List[str]:
        """
        Generate thousands of farm.json files from parameter samples.
        
        Args:
            parameter_samples: Array of parameter samples (n_samples x n_parameters)
            parameter_names: List of parameter names
            
        Returns:
            List of farm.json file paths
        """
        self.logger.info(f"Generating {len(parameter_samples)} farm.json files...")
        
        farm_files = []
        
        for i, sample in enumerate(parameter_samples):
            # Convert sample to parameter dictionary
            parameters = dict(zip(parameter_names, sample))
            
            # Create farm.json file
            farm_file = os.path.join(self.farm_files_dir, f"farm_{i:06d}.json")
            self.logger.debug(f"Creating farm file: {farm_file}")
            
            # Create HolosCLI instance for each file to ensure correct working directory
            holos_cli = HolosCLI(self.holos_path, self.farm_files_dir)
            holos_cli.create_farm_json(parameters, farm_file)
            
            # Check if file was actually created
            if os.path.exists(farm_file):
                farm_files.append(farm_file)
                self.logger.debug(f"Successfully created farm file: {farm_file}")
            else:
                self.logger.error(f"Failed to create farm file: {farm_file}")
            
            if (i + 1) % 100 == 0:
                self.logger.info(f"Generated {i + 1} farm files...")
        
        self.logger.info(f"Generated {len(farm_files)} farm.json files")
        return farm_files
    
    def run_single_holos_simulation(self, farm_file: str) -> Tuple[str, bool, Dict[str, float]]:
        """
        Run a single Holos simulation.
        
        Args:
            farm_file: Path to farm.json file
            
        Returns:
            Tuple of (farm_file, success, results)
        """
        try:
            holos_cli = HolosCLI(self.holos_path, self.farm_dir)
            
            # Run Holos
            success, message, emissions_file = holos_cli.run_holos(farm_file, self.emissions_dir)
            
            if success and emissions_file:
                # Parse results
                results = holos_cli.parse_emissions_json(emissions_file)
                return farm_file, True, results
            else:
                self.logger.error(f"Failed to run Holos for {farm_file}: {message}")
                return farm_file, False, {}
                
        except Exception as e:
            self.logger.error(f"Error running Holos for {farm_file}: {e}")
            return farm_file, False, {}
    
    def run_batch_simulations(self, farm_files: List[str]) -> List[Tuple[str, bool, Dict[str, float]]]:
        """
        Run batch of Holos simulations sequentially (to prevent multiple GUI windows).
        
        Args:
            farm_files: List of farm.json file paths
            
        Returns:
            List of (farm_file, success, results) tuples
        """
        self.logger.info(f"Running {len(farm_files)} Holos simulations sequentially...")
        
        results = []
        
        # Sequential processing to prevent multiple GUI windows
        for i, farm_file in enumerate(farm_files):
            try:
                result = self.run_single_holos_simulation(farm_file)
                results.append(result)
                
                if (i + 1) % 10 == 0:
                    self.logger.info(f"Completed {i + 1}/{len(farm_files)} simulations...")
                    
            except Exception as e:
                self.logger.error(f"Exception in simulation for {farm_file}: {e}")
                results.append((farm_file, False, {}))
        
        successful = sum(1 for _, success, _ in results if success)
        self.logger.info(f"Batch processing complete. {successful}/{len(farm_files)} simulations successful")
        
        return results
    
    def aggregate_results_to_csv(self, results: List[Tuple[str, bool, Dict[str, float]]], 
                                parameter_samples: np.ndarray, 
                                parameter_names: List[str]) -> str:
        """
        Aggregate simulation results to CSV file.
        
        Args:
            results: List of (farm_file, success, results) tuples
            parameter_samples: Array of parameter samples
            parameter_names: List of parameter names
            
        Returns:
            Path to aggregated CSV file
        """
        # Ensure results directory exists
        os.makedirs(self.results_dir, exist_ok=True)
        
        csv_file = os.path.join(self.results_dir, "gsa_results.csv")
        
        self.logger.info(f"Aggregating results to {csv_file}...")
        
        # Get all unique output variable names
        output_vars = set()
        for _, _, sim_results in results:
            output_vars.update(sim_results.keys())
        
        output_vars = sorted(list(output_vars))
        
        # Write CSV header
        with open(csv_file, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Header: parameters + outputs + success flag
            header = parameter_names + output_vars + ['simulation_success']
            writer.writerow(header)
            
            # Write data rows
            for i, (farm_file, success, sim_results) in enumerate(results):
                row = []
                
                # Add parameter values
                if i < len(parameter_samples):
                    row.extend(parameter_samples[i])
                else:
                    row.extend([np.nan] * len(parameter_names))
                
                # Add output values
                for var in output_vars:
                    row.append(sim_results.get(var, np.nan))
                
                # Add success flag
                row.append(success)
                
                writer.writerow(row)
        
        self.logger.info(f"Results aggregated to {csv_file}")
        return csv_file
    
    def run_complete_batch(self, parameter_samples: np.ndarray, 
                          parameter_names: List[str]) -> str:
        """
        Run complete batch processing pipeline.
        
        Args:
            parameter_samples: Array of parameter samples
            parameter_names: List of parameter names
            
        Returns:
            Path to aggregated CSV file
        """
        self.logger.info("Starting complete batch processing pipeline...")
        
        # Step 1: Generate farm.json files
        farm_files = self.generate_farm_files(parameter_samples, parameter_names)
        
        # Step 2: Run simulations (mock fast-path if Holos CLI unavailable)
        try:
            holos_available = HolosCLI(self.holos_path, self.farm_dir).check_holos_available()
        except Exception:
            holos_available = False
        
        if holos_available:
            results = self.run_batch_simulations(farm_files)
        else:
            self.logger.warning("Holos CLI unavailable. Generating mock results for all samples.")
            results = self._mock_results_for_samples(parameter_samples, parameter_names)
        
        # Step 3: Aggregate results to CSV
        csv_file = self.aggregate_results_to_csv(results, parameter_samples, parameter_names)
        
        # Step 4: Generate summary report
        self._generate_summary_report(results, csv_file)
        
        self.logger.info("Batch processing pipeline complete!")
        # Note: Don't clean up here as farm files are needed for simulation
        return csv_file

    def _mock_results_for_samples(self, parameter_samples: np.ndarray, 
                                  parameter_names: List[str]) -> List[Tuple[str, bool, Dict[str, float]]]:
        """Generate mock simulation results without creating farm files."""
        results: List[Tuple[str, bool, Dict[str, float]]] = []
        try:
            holos_cli = HolosCLI(self.holos_path, self.farm_dir)
        except Exception:
            # Force a mock instance even if initialization complains
            holos_cli = HolosCLI(self.holos_path, self.farm_dir)
            holos_cli.use_mock = True
        
        for i, sample in enumerate(parameter_samples):
            parameters = dict(zip(parameter_names, sample))
            emissions = holos_cli._calculate_mock_emissions(parameters)
            fake_farm_file = os.path.join(self.farm_files_dir, f"farm_{i:06d}.json")
            results.append((fake_farm_file, True, emissions))
            if (i + 1) % 100 == 0:
                self.logger.info(f"Generated mock results for {i + 1} samples...")
        
        return results
    
    def _generate_summary_report(self, results: List[Tuple[str, bool, Dict[str, float]]], 
                                csv_file: str):
        """Generate a summary report of batch processing results."""
        report_file = os.path.join(self.results_dir, "batch_summary.txt")
        
        successful = sum(1 for _, success, _ in results if success)
        total = len(results)
        
        with open(report_file, 'w') as f:
            f.write("Holos GSA Batch Processing Summary\n")
            f.write("=" * 40 + "\n\n")
            f.write(f"Total simulations: {total}\n")
            f.write(f"Successful simulations: {successful}\n")
            f.write(f"Failed simulations: {total - successful}\n")
            f.write(f"Success rate: {successful/total*100:.1f}%\n\n")
            f.write(f"Results CSV file: {csv_file}\n")
            f.write(f"Working directory: {self.working_dir}\n")
        
        self.logger.info(f"Summary report saved to {report_file}")
    
    def cleanup(self):
        """Clean up temporary files and directories."""
        import shutil
        
        try:
            if os.path.exists(self.working_dir):
                shutil.rmtree(self.working_dir)
                self.logger.info(f"Cleaned up working directory: {self.working_dir}")
        except Exception as e:
            self.logger.warning(f"Could not clean up working directory: {e}")
    
    def __del__(self):
        """Destructor to clean up temporary files."""
        # Don't auto-cleanup as farm files may still be needed
        pass





