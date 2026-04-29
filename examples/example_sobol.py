#!/usr/bin/env python3
"""
Example script for running Sobol sensitivity analysis.

This script demonstrates how to use the GSA tool programmatically
for Sobol indices analysis.
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from gsa_methods import SobolIndices
from holos_interface import HolosModelWrapper
from visualization import GSAPlotter, InteractivePlotter
from utils import ConfigManager, FileUtils, OutputManager


def main():
    """Run example Sobol analysis."""
    print("Sobol Sensitivity Analysis Example")
    print("=" * 40)
    
    # Load configuration
    config_manager = ConfigManager()
    config = config_manager.load_config("parameters")
    
    # Initialize Sobol analysis first to get parameter names
    sobol_analysis = SobolIndices(
        parameters=config['parameters'],
        n_samples=500,  # Smaller sample for example
        calc_second_order=True
    )
    
    # Initialize Holos model wrapper (using mock for example)
    holos_wrapper = HolosModelWrapper(
        use_mock=True, 
        parameter_names=sobol_analysis.parameter_names
    )
    print(f"Using Holos interface: {holos_wrapper.interface_type}")
    
    print(f"Running Sobol analysis with {sobol_analysis.n_samples} samples...")
    
    # Run analysis
    results = sobol_analysis.run_analysis(holos_wrapper.run_simulation)
    
    # Print results
    print("\nResults:")
    print(sobol_analysis.get_summary())
    
    # Initialize output manager
    output_manager = OutputManager("example_sobol_outputs")
    
    # Save results using output manager
    results_file = output_manager.save_results(results, "example_sobol_results.json")
    print(f"Results saved to: {results_file}")
    
    # Generate plots
    print("\nGenerating plots...")
    plotter = GSAPlotter()
    
    # Sobol indices plot
    sobol_plot = plotter.plot_sobol_indices(results)
    output_manager.save_plot(sobol_plot, "example_sobol_indices.png")
    
    # Parameter ranking plot
    ranking_plot = plotter.plot_parameter_ranking(results, method='sobol')
    output_manager.save_plot(ranking_plot, "example_sobol_ranking.png")
    
    # Interactive plot
    interactive_plotter = InteractivePlotter()
    interactive_plot = interactive_plotter.create_sobol_interactive_plot(results)
    output_manager.save_plot(interactive_plot, "example_sobol_interactive.html", interactive=True)
    
    # Create summary report
    success_rate = results.get('metadata', {}).get('success_rate', 100.0)
    n_samples = results.get('metadata', {}).get('n_samples', 500)
    summary_report = output_manager.create_summary_report(results, 'sobol', success_rate, n_samples)
    
    # Create index HTML
    index_file = output_manager.create_index_html()
    
    print(f"All outputs saved to: {output_manager.get_session_dir()}")
    print(f"Index file: {index_file}")
    
    print("\nExample complete!")


if __name__ == "__main__":
    main()




