#!/usr/bin/env python3
"""
Example script for running Morris sensitivity analysis.

This script demonstrates how to use the GSA tool programmatically
for Elementary Effects (Morris) analysis.
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from gsa_methods import ElementaryEffects
from holos_interface import HolosModelWrapper
from visualization import GSAPlotter, InteractivePlotter
from utils import ConfigManager, FileUtils, OutputManager


def main():
    """Run example Morris analysis."""
    print("Morris Sensitivity Analysis Example")
    print("=" * 40)
    
    # Load configuration
    config_manager = ConfigManager()
    config = config_manager.load_config("parameters")
    
    # Initialize Morris analysis first to get parameter names
    morris_analysis = ElementaryEffects(
        parameters=config['parameters'],
        n_samples=1000,
        n_trajectories=20,
        levels=4
    )
    
    # Initialize Holos model wrapper (using mock for example)
    holos_wrapper = HolosModelWrapper(
        use_mock=True, 
        parameter_names=morris_analysis.parameter_names
    )
    print(f"Using Holos interface: {holos_wrapper.interface_type}")
    
    print(f"Running Morris analysis with {morris_analysis.n_trajectories} trajectories...")
    
    # Run analysis
    results = morris_analysis.run_analysis(holos_wrapper.run_simulation)
    
    # Print results
    print("\nResults:")
    print(morris_analysis.get_summary())
    
    # Get influential parameters
    influential = morris_analysis.get_influential_parameters(threshold=0.1)
    print(f"\nInfluential parameters (μ* >= 0.1): {influential}")
    
    # Initialize output manager
    output_manager = OutputManager("example_morris_outputs")
    
    # Save results using output manager
    results_file = output_manager.save_results(results, "example_morris_results.json")
    print(f"Results saved to: {results_file}")
    
    # Generate plots
    print("\nGenerating plots...")
    plotter = GSAPlotter()
    
    # Morris results plot
    morris_plot = plotter.plot_morris_results(results)
    output_manager.save_plot(morris_plot, "example_morris_results.png")
    
    # Parameter ranking plot
    ranking_plot = plotter.plot_parameter_ranking(results, method='morris')
    output_manager.save_plot(ranking_plot, "example_morris_ranking.png")
    
    # Interactive plot
    interactive_plotter = InteractivePlotter()
    interactive_plot = interactive_plotter.create_morris_interactive_plot(results)
    output_manager.save_plot(interactive_plot, "example_morris_interactive.html", interactive=True)
    
    # Create summary report
    success_rate = 100.0  # Morris analysis completed successfully
    n_samples = len(results.get('mu', []))
    summary_report = output_manager.create_summary_report(results, 'morris', success_rate, n_samples)
    
    # Create index HTML
    index_file = output_manager.create_index_html()
    
    print(f"All outputs saved to: {output_manager.get_session_dir()}")
    print(f"Index file: {index_file}")
    
    print("\nExample complete!")


if __name__ == "__main__":
    main()
