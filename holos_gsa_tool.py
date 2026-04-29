#!/usr/bin/env python3
"""
Holos Global Sensitivity Analysis Tool

This is the main tool for running Global Sensitivity Analysis on the Holos model.
It follows the actual requirements:
1. Runs independently via Python scripts that automate Holos CLI batch runs
2. Accepts user-defined parameter space from params.txt
3. Generates and modifies thousands of farm.json files based on sampled inputs
4. Launches Holos CLI in batch and waits for emission output
5. Extracts results from emissions.json and aggregates them into a single CSV
6. Performs sensitivity analysis using SALib
7. Creates automated plots of Sobol indices
8. Handles basic errors (missing files, failed runs)
9. Focuses on Total GHG emissions (CO2e) as primary metric

Usage:
    python holos_gsa_tool.py --method sobol --samples 1000
    python holos_gsa_tool.py --method morris --samples 500 --trajectories 20
"""

import argparse
import os
import sys
import json
import logging
import traceback
from pathlib import Path
import numpy as np
import pandas as pd

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('holos_gsa.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from gsa_methods import SobolIndices, ElementaryEffects
from holos_interface import HolosCLI, HolosBatchProcessor
from visualization import GSAPlotter, InteractivePlotter
from visualization.visualization_manager import VisualizationManager
from utils import FileUtils, OutputManager


def load_parameters_from_file(params_file: str = "params.txt") -> dict:
    """
    Load parameters from params.txt file.
    
    Args:
        params_file: Path to params.txt file
        
    Returns:
        Dictionary of parameters with bounds and types
    """
    parameters = {}
    
    if not os.path.exists(params_file):
        logger.error(f"Parameter file not found: {params_file}")
        logger.info("Please create a params.txt file with the following format:")
        logger.info("parameter_name,min_value,max_value,parameter_type,unit,description")
        sys.exit(1)
    
    with open(params_file, 'r') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if line and not line.startswith('#'):
                parts = line.split(',')
                if len(parts) >= 5:
                    name = parts[0].strip()
                    min_val = float(parts[1].strip())
                    max_val = float(parts[2].strip())
                    param_type = parts[3].strip()
                    unit = parts[4].strip()
                    description = parts[5].strip() if len(parts) > 5 else ""
                    
                    parameters[name] = {
                        "min": min_val,
                        "max": max_val,
                        "type": param_type,
                        "unit": unit,
                        "description": description
                    }
                else:
                    logger.warning(f"Invalid parameter line {line_num}: {line}")
    
    logger.info(f"Loaded {len(parameters)} parameters from {params_file}")
    return parameters


def run_sobol_analysis(parameters: dict, n_samples: int, output_manager: OutputManager, 
                      holos_path: str = "holos") -> dict:
    """
    Run Sobol sensitivity analysis.
    
    Args:
        parameters: Dictionary of parameters
        n_samples: Number of samples
        output_manager: Output manager instance
        holos_path: Path to Holos CLI
        
    Returns:
        Sobol analysis results
    """
    logger.info(f"Running Sobol analysis with {n_samples} samples...")
    
    # Initialize Sobol analysis
    sobol_analysis = SobolIndices(
        parameters=parameters,
        n_samples=n_samples,
        calc_second_order=True
    )
    
    # Initialize batch processor
    batch_processor = HolosBatchProcessor(holos_path, str(output_manager.get_temp_dir()))
    
    # Generate parameter samples
    samples = sobol_analysis.generate_samples()
    parameter_names = sobol_analysis.parameter_names
    
    logger.info(f"Generated {len(samples)} parameter samples")
    
    # Run batch processing
    csv_file = batch_processor.run_complete_batch(samples, parameter_names)
    
    # Load results from CSV
    df = pd.read_csv(csv_file)
    
    # Extract model outputs (focus on Total GHG emissions)
    if 'total_ghg_emissions_co2e' in df.columns:
        model_outputs = df['total_ghg_emissions_co2e'].values
    elif 'total_emissions' in df.columns:
        model_outputs = df['total_emissions'].values
    else:
        logger.error("No suitable output column found in results")
        return {}
    
    # Keep outputs length aligned to Saltelli blocks; analyzer will drop incomplete blocks
    n_total = len(model_outputs)
    n_nans = int(np.isnan(model_outputs).sum())
    logger.info(f"Collected {n_total} simulations ({n_total - n_nans} valid, {n_nans} NaN)")
    
    # Perform Sobol analysis
    results = sobol_analysis.analyze(model_outputs, samples)
    
    # Add metadata
    results['metadata'] = {
        'method': 'sobol',
        'n_samples': len(samples),
        'n_valid': len(model_outputs),
        'success_rate': len(model_outputs) / len(samples) * 100,
        'parameter_names': parameter_names,
        'output_metric': 'total_ghg_emissions_co2e'
    }
    
    return results


def run_morris_analysis(parameters: dict, n_samples: int, n_trajectories: int, 
                       levels: int, output_manager: OutputManager, holos_path: str = "holos") -> dict:
    """
    Run Morris sensitivity analysis.
    
    Args:
        parameters: Dictionary of parameters
        n_samples: Number of samples
        n_trajectories: Number of trajectories
        levels: Number of levels
        output_manager: Output manager instance
        holos_path: Path to Holos CLI
        
    Returns:
        Morris analysis results
    """
    logger.info(f"Running Morris analysis with {n_trajectories} trajectories...")
    
    # Initialize Morris analysis
    morris_analysis = ElementaryEffects(
        parameters=parameters,
        n_samples=n_samples,
        n_trajectories=n_trajectories,
        levels=levels
    )
    
    # Initialize batch processor
    batch_processor = HolosBatchProcessor(holos_path, str(output_manager.get_temp_dir()))
    
    # Generate parameter samples
    samples = morris_analysis.generate_samples()
    parameter_names = morris_analysis.parameter_names
    
    logger.info(f"Generated {len(samples)} parameter samples")
    
    # Run batch processing
    csv_file = batch_processor.run_complete_batch(samples, parameter_names)
    
    # Load results from CSV
    df = pd.read_csv(csv_file)
    
    # Extract model outputs (focus on Total GHG emissions)
    if 'total_ghg_emissions_co2e' in df.columns:
        model_outputs = df['total_ghg_emissions_co2e'].values
    elif 'total_emissions' in df.columns:
        model_outputs = df['total_emissions'].values
    else:
        logger.error("No suitable output column found in results")
        return {}
    
    # Remove NaN values
    valid_mask = ~np.isnan(model_outputs)
    model_outputs = model_outputs[valid_mask]
    samples = samples[valid_mask]
    
    logger.info(f"Using {len(model_outputs)} valid simulations for analysis")
    
    # Perform Morris analysis
    results = morris_analysis.analyze(model_outputs, samples)
    
    # Add metadata
    results['metadata'] = {
        'method': 'morris',
        'n_samples': len(samples),
        'n_valid': len(model_outputs),
        'success_rate': len(model_outputs) / len(samples) * 100,
        'parameter_names': parameter_names,
        'output_metric': 'total_ghg_emissions_co2e'
    }
    
    return results


def generate_plots(results: dict, method: str, output_manager: OutputManager, interactive: bool = False):
    """
    Generate comprehensive visualizations for sensitivity analysis results.
    
    Args:
        results: Analysis results
        method: Analysis method ('sobol' or 'morris')
        output_manager: Output manager instance
        interactive: Whether to generate interactive plots
    """
    logger.info("Generating comprehensive visualizations...")
    
    try:
        # Create visualization manager
        viz_manager = VisualizationManager(
            output_dir=str(output_manager.get_session_dir()),
            theme='professional'
        )
        
        # Generate comprehensive visualizations
        session_id = output_manager.session_timestamp
        generated_files = viz_manager.generate_comprehensive_visualizations(
            results, method, session_id
        )
        
        # Create visualization index
        index_file = viz_manager.create_visualization_index(generated_files, method, session_id)
        
        logger.info(f"Generated {len(generated_files)} visualizations")
        logger.info(f"Visualization index: {index_file}")
        
        # Log generated files by category
        static_plots = [k for k in generated_files.keys() if 'png' in generated_files[k]]
        interactive_plots = [k for k in generated_files.keys() if 'html' in generated_files[k]]
        reports = [k for k in generated_files.keys() if k in ['summary_report', 'results_json', 'parameters_csv']]
        
        logger.info(f"Static plots: {len(static_plots)}")
        logger.info(f"Interactive plots: {len(interactive_plots)}")
        logger.info(f"Reports & data: {len(reports)}")
        
        return generated_files
        
    except Exception as e:
        logger.error(f"Error generating visualizations: {e}")
        logger.error(traceback.format_exc())
        
        # Fallback to basic plotting
        logger.info("Falling back to basic plotting...")
        plotter = GSAPlotter()
        
        try:
            if method == 'sobol':
                fig_sobol = plotter.plot_sobol_indices(results)
                output_manager.save_plot(fig_sobol, 'sobol_indices.png')
                
                fig_ranking = plotter.plot_parameter_ranking(results, method='sobol')
                output_manager.save_plot(fig_ranking, 'parameter_ranking.png')
            elif method == 'morris':
                fig_morris = plotter.plot_morris_results(results)
                output_manager.save_plot(fig_morris, 'morris_results.png')
                
                fig_ranking = plotter.plot_parameter_ranking(results, method='morris')
                output_manager.save_plot(fig_ranking, 'parameter_ranking.png')
            
            logger.info("Basic plots generated successfully")
            
        except Exception as e2:
            logger.error(f"Error in fallback plotting: {e2}")




def main():
    """Main function for the Holos GSA tool."""
    parser = argparse.ArgumentParser(
        description="Holos Global Sensitivity Analysis Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python holos_gsa_tool.py --method sobol --samples 1000
  python holos_gsa_tool.py --method morris --samples 500 --trajectories 20
  python holos_gsa_tool.py --method sobol --samples 2000 --holos_path /path/to/holos
        """
    )
    
    parser.add_argument("--method", type=str, required=True, choices=["sobol", "morris"],
                       help="GSA method to use (sobol or morris)")
    parser.add_argument("--samples", type=int, default=1000,
                       help="Number of samples for GSA (default: 1000)")
    parser.add_argument("--trajectories", type=int, default=20,
                       help="Number of trajectories for Morris method (default: 20)")
    parser.add_argument("--levels", type=int, default=4,
                       help="Number of levels for Morris method (default: 4)")
    parser.add_argument("--params", type=str, default="params.txt",
                       help="Path to parameters file (default: params.txt)")
    parser.add_argument("--holos_path", type=str, default="holos",
                       help="Path to Holos CLI executable (default: holos)")
    parser.add_argument("--output", type=str, default="gsa_results",
                       help="Output directory (default: gsa_results)")
    parser.add_argument("--interactive", action="store_true",
                       help="Generate interactive plots")
    parser.add_argument("--no_plots", action="store_true",
                       help="Skip plot generation")
    
    args = parser.parse_args()
    
    try:
        # Initialize centralized output manager
        output_manager = OutputManager(args.output)
        
        # Load parameters
        parameters = load_parameters_from_file(args.params)
        if not parameters:
            logger.error("No valid parameters loaded")
            sys.exit(1)
        
        # Check if Holos CLI is available
        holos_cli = HolosCLI(args.holos_path)
        if not holos_cli.check_holos_available():
            logger.warning("Holos CLI not found. The tool will use mock simulations.")
            logger.info("To use real Holos CLI, ensure it's installed and in your PATH")
        
        # Run analysis
        logger.info(f"Starting {args.method.upper()} analysis...")
        
        if args.method == 'sobol':
            results = run_sobol_analysis(parameters, args.samples, output_manager, args.holos_path)
        elif args.method == 'morris':
            results = run_morris_analysis(parameters, args.samples, args.trajectories, 
                                        args.levels, output_manager, args.holos_path)
        
        if not results:
            logger.error("Analysis failed - no results generated")
            sys.exit(1)
        
        # Save results using output manager
        results_file = output_manager.save_results(results, f'{args.method}_results.json')
        
        # Generate comprehensive visualizations
        if not args.no_plots:
            generated_files = generate_plots(results, args.method, output_manager, args.interactive)
        
        # Generate summary report
        success_rate = results.get('metadata', {}).get('success_rate', 0.0)
        n_samples = results.get('metadata', {}).get('n_samples', 0)
        summary_report = output_manager.create_summary_report(results, args.method, success_rate, n_samples)
        
        # Create index HTML for easy navigation
        index_file = output_manager.create_index_html()
        
        # Print summary
        logger.info("\n" + "=" * 50)
        logger.info("ANALYSIS COMPLETE")
        logger.info("=" * 50)
        logger.info(f"Method: {args.method.upper()}")
        logger.info(f"Output Metric: Total GHG Emissions (CO2e)")
        logger.info(f"Session Directory: {output_manager.get_session_dir()}")
        logger.info(f"Index File: {index_file}")
        
        if 'metadata' in results:
            meta = results['metadata']
            logger.info(f"Valid Simulations: {meta.get('n_valid', 'N/A')}/{meta.get('n_samples', 'N/A')}")
            logger.info(f"Success Rate: {meta.get('success_rate', 'N/A'):.1f}%")
        
        # Show comprehensive output summary
        summary = output_manager.get_output_summary()
        logger.info(f"Output Summary: {summary['directories']}")
        
        if not args.no_plots and 'generated_files' in locals() and generated_files is not None:
            logger.info("\n" + "=" * 50)
            logger.info("VISUALIZATION SUMMARY")
            logger.info("=" * 50)
            
            # Count files by type
            static_count = len([f for f in generated_files.values() if f.endswith('.png')])
            interactive_count = len([f for f in generated_files.values() if f.endswith('.html')])
            report_count = len([f for f in generated_files.values() if f.endswith(('.txt', '.json', '.csv'))])
            
            logger.info(f"Static Plots (PNG): {static_count}")
            logger.info(f"Interactive Plots (HTML): {interactive_count}")
            logger.info(f"Reports & Data: {report_count}")
            logger.info(f"Total Visualizations: {len(generated_files)}")
            
            # Show key files
            if 'dashboard' in generated_files:
                logger.info(f"Main Dashboard: {generated_files['dashboard']}")
            if 'summary_report' in generated_files:
                logger.info(f"Summary Report: {generated_files['summary_report']}")
        elif not args.no_plots:
            logger.info("\n" + "=" * 50)
            logger.info("VISUALIZATION SUMMARY")
            logger.info("=" * 50)
            logger.info("Basic plots generated (advanced visualization failed)")
            logger.info(f"Check plots directory: {output_manager.get_plots_dir()}")
        
        logger.info("Analysis complete!")
        
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
