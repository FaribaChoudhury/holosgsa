#!/usr/bin/env python3
"""
Comprehensive visualization manager for GSA analysis.

Organizes and manages all visualization types in a structured directory
system with high-quality, complex plots for different analysis aspects.
"""

import os
import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.figure_factory as ff
from plotly.offline import plot
import warnings
warnings.filterwarnings('ignore')

from .advanced_plotter import AdvancedPlotter
from .dashboard_generator import DashboardGenerator

class VisualizationManager:
    """
    Comprehensive visualization manager for GSA analysis.
    
    Organizes visualizations into clear directory structure:
    - static_plots/     - High-quality static plots (PNG, PDF)
    - interactive_plots/ - Interactive HTML plots
    - dashboards/       - Comprehensive HTML dashboards
    - reports/          - Statistical analysis reports
    - data_exports/     - Exported data files
    """
    
    def __init__(self, output_dir: str, theme: str = 'professional'):
        """
        Initialize the visualization manager.
        
        Args:
            output_dir: Base output directory
            theme: Visualization theme
        """
        self.output_dir = Path(output_dir)
        self.theme = theme
        
        # Initialize components
        self.advanced_plotter = AdvancedPlotter(style=theme)
        self.dashboard_generator = DashboardGenerator(theme=theme)
        
        # Create directory structure
        self.create_directory_structure()
        
    def create_directory_structure(self):
        """Create organized directory structure for visualizations."""
        self.directories = {
            'static_plots': self.output_dir / 'plots',
            'interactive_plots': self.output_dir / 'interactive', 
            'dashboards': self.output_dir / 'dashboards',
            'reports': self.output_dir / 'reports',
            'data_exports': self.output_dir / 'data',
            'sobol_plots': self.output_dir / 'plots' / 'sobol',
            'morris_plots': self.output_dir / 'plots' / 'morris',
            'comparison_plots': self.output_dir / 'plots' / 'comparison',
            'statistical_plots': self.output_dir / 'plots' / 'statistical',
            'advanced_plots': self.output_dir / 'plots' / 'advanced'
        }
        
        # Create all directories
        for dir_path in self.directories.values():
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def generate_comprehensive_visualizations(self, results: Dict[str, Any], 
                                            method: str, session_id: str) -> Dict[str, str]:
        """
        Generate comprehensive visualizations for GSA results.
        
        Args:
            results: Analysis results dictionary
            method: Analysis method ('sobol' or 'morris')
            session_id: Session identifier
            
        Returns:
            Dictionary mapping plot types to file paths
        """
        generated_files = {}
        
        # 1. Basic sensitivity plots
        basic_plots = self.generate_basic_sensitivity_plots(results, method, session_id)
        generated_files.update(basic_plots)
        
        # 2. Advanced statistical plots
        statistical_plots = self.generate_statistical_analysis_plots(results, method, session_id)
        generated_files.update(statistical_plots)
        
        # 3. Heatmap visualizations
        heatmap_plots = self.generate_heatmap_visualizations(results, method, session_id)
        generated_files.update(heatmap_plots)
        
        # 4. 3D and surface plots
        surface_plots = self.generate_3d_visualizations(results, method, session_id)
        generated_files.update(surface_plots)
        
        # 5. Network and correlation plots
        network_plots = self.generate_network_visualizations(results, method, session_id)
        generated_files.update(network_plots)
        
        # 6. Interactive dashboards
        interactive_plots = self.generate_interactive_plots(results, method, session_id)
        generated_files.update(interactive_plots)
        
        # 7. Comprehensive dashboard
        dashboard_file = self.generate_comprehensive_dashboard(results, method, session_id)
        generated_files['dashboard'] = dashboard_file
        
        # 8. Data exports
        export_files = self.generate_data_exports(results, method, session_id)
        generated_files.update(export_files)
        
        # 9. Summary report
        report_file = self.generate_summary_report(results, method, session_id)
        generated_files['summary_report'] = report_file
        
        return generated_files
    
    def generate_basic_sensitivity_plots(self, results: Dict[str, Any], 
                                       method: str, session_id: str) -> Dict[str, str]:
        """Generate basic sensitivity analysis plots."""
        generated_files = {}
        
        if method == 'sobol':
            first_order = results.get('first_order', {})
            total_order = results.get('total_order', {})
        else:
            first_order = results.get('mu_star', {})
            total_order = results.get('sigma', {})
        
        if not first_order:
            return generated_files
        
        param_names = list(first_order.keys())
        
        # Handle different data structures for Sobol vs Morris
        if method == 'sobol':
            first_values = [first_order[param]['index'] for param in param_names]
            total_values = [total_order[param]['index'] for param in param_names]
        else:  # Morris method
            first_values = [first_order[param] for param in param_names]
            total_values = [total_order[param] for param in param_names]
        
        # 1. Sobol indices comparison
        fig, ax = plt.subplots(figsize=(14, 8))
        x = np.arange(len(param_names))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, first_values, width, label='First-Order', 
                      color=self.advanced_plotter.colors['primary'], alpha=0.8)
        bars2 = ax.bar(x + width/2, total_values, width, label='Total-Order',
                      color=self.advanced_plotter.colors['secondary'], alpha=0.8)
        
        ax.set_xlabel('Parameters')
        ax.set_ylabel('Sensitivity Index')
        ax.set_title(f'{method.upper()} Sensitivity Indices Comparison')
        ax.set_xticks(x)
        ax.set_xticklabels(param_names, rotation=45, ha='right')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Add value labels on bars
        for bar in bars1:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                   f'{height:.3f}', ha='center', va='bottom', fontsize=9)
        
        for bar in bars2:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                   f'{height:.3f}', ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        file_path = self.directories['sobol_plots'] / f'{method}_indices_comparison_{session_id}.png'
        fig.savefig(file_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        generated_files['indices_comparison'] = str(file_path)
        
        # 2. Parameter ranking
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Calculate importance scores
        importance_scores = [(first_values[i] + total_values[i]) / 2 for i in range(len(param_names))]
        sorted_data = sorted(zip(param_names, importance_scores), key=lambda x: x[1], reverse=True)
        sorted_names, sorted_scores = zip(*sorted_data)
        
        bars = ax.barh(range(len(sorted_names)), sorted_scores, 
                      color=self.advanced_plotter.colors['accent'], alpha=0.8)
        
        ax.set_yticks(range(len(sorted_names)))
        ax.set_yticklabels(sorted_names)
        ax.set_xlabel('Importance Score')
        ax.set_title(f'Parameter Importance Ranking - {method.upper()} Analysis')
        ax.grid(True, alpha=0.3, axis='x')
        
        # Add value labels
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width + 0.01, bar.get_y() + bar.get_height()/2,
                   f'{width:.3f}', ha='left', va='center', fontsize=9)
        
        plt.tight_layout()
        file_path = self.directories['sobol_plots'] / f'{method}_parameter_ranking_{session_id}.png'
        fig.savefig(file_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        generated_files['parameter_ranking'] = str(file_path)
        
        # 3. Confidence intervals
        fig, ax = plt.subplots(figsize=(14, 8))
        
        ci_low = [first_order[param]['confidence_low'] for param in param_names]
        ci_high = [first_order[param]['confidence_high'] for param in param_names]
        ci_center = first_values
        
        # Create error bars (ensure no negative values)
        yerr_low = [max(0, ci_center[i] - ci_low[i]) for i in range(len(ci_center))]
        yerr_high = [max(0, ci_high[i] - ci_center[i]) for i in range(len(ci_center))]
        
        bars = ax.bar(param_names, ci_center, yerr=[yerr_low, yerr_high],
                     color=self.advanced_plotter.colors['warning'], alpha=0.8,
                     capsize=5)
        
        ax.set_xlabel('Parameters')
        ax.set_ylabel('Sensitivity Index')
        ax.set_title(f'{method.upper()} Sensitivity Indices with Confidence Intervals')
        ax.tick_params(axis='x', rotation=45)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        file_path = self.directories['sobol_plots'] / f'{method}_confidence_intervals_{session_id}.png'
        fig.savefig(file_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        generated_files['confidence_intervals'] = str(file_path)
        
        return generated_files
    
    def generate_statistical_analysis_plots(self, results: Dict[str, Any], 
                                          method: str, session_id: str) -> Dict[str, str]:
        """Generate statistical analysis plots."""
        generated_files = {}
        
        # Use the advanced plotter for statistical plots
        statistical_figures = self.advanced_plotter.create_statistical_analysis_plots(results, method)
        
        plot_names = ['box_plot', 'violin_plot', 'qq_plot', 'correlation_heatmap']
        
        for i, fig in enumerate(statistical_figures):
            if i < len(plot_names):
                file_path = self.directories['statistical_plots'] / f'{method}_{plot_names[i]}_{session_id}.png'
                fig.savefig(file_path, dpi=300, bbox_inches='tight')
                generated_files[plot_names[i]] = str(file_path)
                plt.close(fig)
        
        return generated_files
    
    def generate_interactive_plots(self, results: Dict[str, Any], 
                                 method: str, session_id: str) -> Dict[str, str]:
        """Generate interactive HTML plots."""
        generated_files = {}
        
        # 1. Comprehensive dashboard
        dashboard_fig = self.advanced_plotter.create_sobol_comprehensive_dashboard(results, method)
        file_path = self.directories['interactive_plots'] / f'{method}_comprehensive_dashboard_{session_id}.html'
        dashboard_fig.write_html(str(file_path))
        generated_files['comprehensive_dashboard'] = str(file_path)
        
        # 2. Parameter network diagram
        network_fig = self.advanced_plotter.create_parameter_network_diagram(results, method)
        file_path = self.directories['interactive_plots'] / f'{method}_network_diagram_{session_id}.html'
        network_fig.write_html(str(file_path))
        generated_files['network_diagram'] = str(file_path)
        
        # 3. Radar chart
        radar_fig = self.advanced_plotter.create_radar_chart(results, method)
        file_path = self.directories['interactive_plots'] / f'{method}_radar_chart_{session_id}.html'
        radar_fig.write_html(str(file_path))
        generated_files['radar_chart'] = str(file_path)
        
        # 4. Waterfall chart
        waterfall_fig = self.advanced_plotter.create_waterfall_chart(results, method)
        file_path = self.directories['interactive_plots'] / f'{method}_waterfall_chart_{session_id}.html'
        waterfall_fig.write_html(str(file_path))
        generated_files['waterfall_chart'] = str(file_path)
        
        return generated_files
    
    def generate_comprehensive_dashboard(self, results: Dict[str, Any], 
                                       method: str, session_id: str) -> str:
        """Generate comprehensive HTML dashboard."""
        dashboard_file = self.dashboard_generator.create_dashboard_html(
            results, method, str(self.directories['dashboards']), session_id
        )
        return dashboard_file
    
    def generate_data_exports(self, results: Dict[str, Any], 
                            method: str, session_id: str) -> Dict[str, str]:
        """Generate data export files."""
        generated_files = {}
        
        # Export results as JSON
        json_file = self.directories['data_exports'] / f'{method}_results_{session_id}.json'
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, default=str)
        generated_files['results_json'] = str(json_file)
        
        # Export parameters as CSV
        if method == 'sobol':
            first_order = results.get('first_order', {})
            total_order = results.get('total_order', {})
        else:
            first_order = results.get('mu_star', {})
            total_order = results.get('sigma', {})
        
        if first_order:
            # Create DataFrame
            data = []
            for param in first_order.keys():
                data.append({
                    'Parameter': param,
                    'First_Order_Index': first_order[param]['index'],
                    'Total_Order_Index': total_order[param]['index'],
                    'Confidence_Low': first_order[param]['confidence_low'],
                    'Confidence_High': first_order[param]['confidence_high']
                })
            
            df = pd.DataFrame(data)
            csv_file = self.directories['data_exports'] / f'{method}_parameters_{session_id}.csv'
            df.to_csv(csv_file, index=False)
            generated_files['parameters_csv'] = str(csv_file)
        
        return generated_files
    
    def generate_summary_report(self, results: Dict[str, Any], 
                              method: str, session_id: str) -> str:
        """Generate comprehensive summary report."""
        report_file = self.directories['reports'] / f'{method}_summary_report_{session_id}.txt'
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"GLOBAL SENSITIVITY ANALYSIS SUMMARY REPORT\n")
            f.write(f"=" * 50 + "\n\n")
            f.write(f"Analysis Method: {method.upper()}\n")
            f.write(f"Session ID: {session_id}\n")
            f.write(f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Metadata
            metadata = results.get('metadata', {})
            f.write(f"ANALYSIS METADATA\n")
            f.write(f"-" * 20 + "\n")
            f.write(f"Total Samples: {metadata.get('n_samples', 'N/A')}\n")
            f.write(f"Valid Simulations: {metadata.get('n_valid', 'N/A')}\n")
            f.write(f"Success Rate: {metadata.get('success_rate', 0):.1f}%\n\n")
            
            # Results summary
            if method == 'sobol':
                first_order = results.get('first_order', {})
                total_order = results.get('total_order', {})
            else:
                first_order = results.get('mu_star', {})
                total_order = results.get('sigma', {})
            
            if first_order:
                f.write(f"SENSITIVITY ANALYSIS RESULTS\n")
                f.write(f"-" * 30 + "\n")
                
                # Sort by importance
                importance_scores = []
                for param in first_order.keys():
                    first_val = first_order[param]['index']
                    total_val = total_order[param]['index']
                    importance_scores.append((param, first_val, total_val, (first_val + total_val) / 2))
                
                importance_scores.sort(key=lambda x: x[3], reverse=True)
                
                f.write(f"{'Parameter':<25} {'First-Order':<12} {'Total-Order':<12} {'Importance':<12}\n")
                f.write(f"-" * 70 + "\n")
                
                for param, first_val, total_val, importance in importance_scores:
                    f.write(f"{param:<25} {first_val:<12.4f} {total_val:<12.4f} {importance:<12.4f}\n")
                
                f.write(f"\nTOP 5 MOST INFLUENTIAL PARAMETERS\n")
                f.write(f"-" * 35 + "\n")
                for i, (param, first_val, total_val, importance) in enumerate(importance_scores[:5]):
                    f.write(f"{i+1}. {param}: {importance:.4f} (S1={first_val:.4f}, ST={total_val:.4f})\n")
        
        return str(report_file)
    
    def create_visualization_index(self, generated_files: Dict[str, str], 
                                 method: str, session_id: str) -> str:
        """Create an index HTML file for easy navigation of all visualizations."""
        index_file = self.output_dir / f"visualization_index_{method}_{session_id}.html"
        
        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>GSA Visualization Index - {method.upper()}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
                .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                h1 {{ color: #2E86AB; text-align: center; margin-bottom: 30px; }}
                .section {{ margin-bottom: 30px; }}
                .section h2 {{ color: #A23B72; border-bottom: 2px solid #F18F01; padding-bottom: 10px; }}
                .file-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }}
                .file-card {{ background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 4px solid #2E86AB; }}
                .file-card h3 {{ margin: 0 0 10px 0; color: #2E86AB; }}
                .file-card p {{ margin: 5px 0; color: #666; }}
                .file-card a {{ color: #2E86AB; text-decoration: none; font-weight: bold; }}
                .file-card a:hover {{ text-decoration: underline; }}
                .metadata {{ background: #e9ecef; padding: 20px; border-radius: 8px; margin-bottom: 30px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🌱 Holos GSA Visualization Index</h1>
                
                <div class="metadata">
                    <h3>Analysis Information</h3>
                    <p><strong>Method:</strong> {method.upper()}</p>
                    <p><strong>Session ID:</strong> {session_id}</p>
                    <p><strong>Generated:</strong> {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p><strong>Total Visualizations:</strong> {len(generated_files)}</p>
                </div>
                
                <div class="section">
                    <h2>📊 Static Plots</h2>
                    <div class="file-grid">
        """
        
        # Add static plots
        static_plots = [k for k in generated_files.keys() if k in ['indices_comparison', 'parameter_ranking', 'confidence_intervals', 'box_plot', 'violin_plot', 'qq_plot', 'correlation_heatmap']]
        for plot_type in static_plots:
            file_path = generated_files[plot_type]
            plot_name = plot_type.replace('_', ' ').title()
            html_content += f"""
                        <div class="file-card">
                            <h3>{plot_name}</h3>
                            <p>High-quality static visualization</p>
                            <a href="{file_path}" target="_blank">View Plot</a>
                        </div>
            """
        
        html_content += """
                    </div>
                </div>
                
                <div class="section">
                    <h2>🎯 Interactive Plots</h2>
                    <div class="file-grid">
        """
        
        # Add interactive plots
        interactive_plots = [k for k in generated_files.keys() if k in ['comprehensive_dashboard', 'network_diagram', 'radar_chart', 'waterfall_chart']]
        for plot_type in interactive_plots:
            file_path = generated_files[plot_type]
            plot_name = plot_type.replace('_', ' ').title()
            html_content += f"""
                        <div class="file-card">
                            <h3>{plot_name}</h3>
                            <p>Interactive HTML visualization</p>
                            <a href="{file_path}" target="_blank">View Interactive Plot</a>
                        </div>
            """
        
        html_content += """
                    </div>
                </div>
                
                <div class="section">
                    <h2>📋 Reports & Data</h2>
                    <div class="file-grid">
        """
        
        # Add reports and data
        report_files = [k for k in generated_files.keys() if k in ['summary_report', 'results_json', 'parameters_csv', 'dashboard']]
        for file_type in report_files:
            file_path = generated_files[file_type]
            file_name = file_type.replace('_', ' ').title()
            html_content += f"""
                        <div class="file-card">
                            <h3>{file_name}</h3>
                            <p>Analysis report or data export</p>
                            <a href="{file_path}" target="_blank">View File</a>
                        </div>
            """
        
        html_content += """
                    </div>
                </div>
                
                <div class="section">
                    <h2>📁 Directory Structure</h2>
                    <p>All files are organized in the following directory structure:</p>
                    <ul>
                        <li><strong>static_plots/</strong> - High-quality static plots (PNG)</li>
                        <li><strong>interactive_plots/</strong> - Interactive HTML visualizations</li>
                        <li><strong>dashboards/</strong> - Comprehensive HTML dashboards</li>
                        <li><strong>reports/</strong> - Text reports and summaries</li>
                        <li><strong>data_exports/</strong> - Exported data files (JSON, CSV)</li>
                    </ul>
                </div>
            </div>
        </body>
        </html>
        """
        
        with open(index_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(index_file)
    
    def generate_heatmap_visualizations(self, results: Dict[str, Any], 
                                      method: str, session_id: str) -> Dict[str, str]:
        """Generate heatmap visualizations for sensitivity analysis."""
        generated_files = {}
        
        if method == 'sobol':
            first_order = results.get('first_order', {})
            total_order = results.get('total_order', {})
        else:
            first_order = results.get('mu_star', {})
            total_order = results.get('sigma', {})
        
        if not first_order:
            return generated_files
        
        param_names = list(first_order.keys())
        first_values = [first_order[param]['index'] for param in param_names]
        total_values = [total_order[param]['index'] for param in param_names]
        
        # Create correlation matrix heatmap
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # First-order indices heatmap
        data_matrix = np.array([first_values, total_values]).T
        im1 = ax1.imshow(data_matrix, cmap='RdYlBu_r', aspect='auto')
        ax1.set_xticks([0, 1])
        ax1.set_xticklabels(['First-Order', 'Total-Order'])
        ax1.set_yticks(range(len(param_names)))
        ax1.set_yticklabels(param_names)
        ax1.set_title('Sensitivity Indices Heatmap')
        
        # Add colorbar
        plt.colorbar(im1, ax=ax1, shrink=0.8)
        
        # Add values to heatmap
        for i in range(len(param_names)):
            for j in range(2):
                text = ax1.text(j, i, f'{data_matrix[i, j]:.3f}',
                               ha="center", va="center", color="black", fontweight='bold')
        
        # Parameter importance heatmap
        importance_data = np.array([first_values, total_values, 
                                  [t - f for f, t in zip(first_values, total_values)]]).T
        im2 = ax2.imshow(importance_data, cmap='viridis', aspect='auto')
        ax2.set_xticks([0, 1, 2])
        ax2.set_xticklabels(['First-Order', 'Total-Order', 'Interaction'])
        ax2.set_yticks(range(len(param_names)))
        ax2.set_yticklabels(param_names)
        ax2.set_title('Parameter Importance Analysis')
        
        plt.colorbar(im2, ax=ax2, shrink=0.8)
        
        plt.tight_layout()
        file_path = self.directories['sobol_plots'] / f'{method}_heatmap_analysis_{session_id}.png'
        plt.savefig(file_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        generated_files['heatmap_analysis'] = str(file_path)
        
        # Create interactive heatmap with Plotly
        fig_plotly = go.Figure(data=go.Heatmap(
            z=data_matrix,
            x=['First-Order', 'Total-Order'],
            y=param_names,
            colorscale='RdYlBu_r',
            text=np.round(data_matrix, 3),
            texttemplate="%{text}",
            textfont={"size": 12},
            hoverongaps=False
        ))
        
        fig_plotly.update_layout(
            title=f'{method.upper()} Sensitivity Indices Heatmap',
            xaxis_title='Index Type',
            yaxis_title='Parameters',
            width=800,
            height=600
        )
        
        interactive_file = self.directories['interactive_plots'] / f'{method}_heatmap_interactive_{session_id}.html'
        fig_plotly.write_html(str(interactive_file))
        generated_files['heatmap_interactive'] = str(interactive_file)
        
        return generated_files
    
    def generate_3d_visualizations(self, results: Dict[str, Any], 
                                 method: str, session_id: str) -> Dict[str, str]:
        """Generate 3D and surface visualizations."""
        generated_files = {}
        
        if method == 'sobol':
            first_order = results.get('first_order', {})
            total_order = results.get('total_order', {})
        else:
            first_order = results.get('mu_star', {})
            total_order = results.get('sigma', {})
        
        if not first_order:
            return generated_files
        
        param_names = list(first_order.keys())
        first_values = [first_order[param]['index'] for param in param_names]
        total_values = [total_order[param]['index'] for param in param_names]
        
        # 3D Bar chart
        fig = plt.figure(figsize=(14, 10))
        ax = fig.add_subplot(111, projection='3d')
        
        xpos = np.arange(len(param_names))
        ypos = np.zeros(len(param_names))
        zpos = np.zeros(len(param_names))
        
        dx = dy = 0.8
        dz1 = first_values
        dz2 = total_values
        
        # First-order bars
        ax.bar3d(xpos, ypos, zpos, dx, dy, dz1, color=self.advanced_plotter.colors['primary'], 
                alpha=0.8, label='First-Order')
        
        # Total-order bars
        ax.bar3d(xpos, ypos + 1, zpos, dx, dy, dz2, color=self.advanced_plotter.colors['secondary'], 
                alpha=0.8, label='Total-Order')
        
        ax.set_xlabel('Parameters')
        ax.set_ylabel('Index Type')
        ax.set_zlabel('Sensitivity Index')
        ax.set_title(f'{method.upper()} 3D Sensitivity Analysis')
        ax.set_xticks(xpos)
        ax.set_xticklabels(param_names, rotation=45)
        ax.set_yticks([0, 1])
        ax.set_yticklabels(['First-Order', 'Total-Order'])
        ax.legend()
        
        file_path = self.directories['advanced_plots'] / f'{method}_3d_analysis_{session_id}.png'
        plt.savefig(file_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        generated_files['3d_analysis'] = str(file_path)
        
        # Interactive 3D surface plot
        if len(param_names) >= 2:
            # Create a surface plot showing interaction effects
            X, Y = np.meshgrid(np.linspace(0, 1, 20), np.linspace(0, 1, 20))
            Z = np.zeros_like(X)
            
            # Simple interaction model (for demonstration)
            for i, param1 in enumerate(param_names[:2]):
                for j, param2 in enumerate(param_names[2:4] if len(param_names) > 2 else param_names[:2]):
                    if i != j:
                        Z += first_values[i] * X + first_values[j] * Y
            
            fig_3d = go.Figure(data=[go.Surface(z=Z, x=X, y=Y, colorscale='Viridis')])
            fig_3d.update_layout(
                title=f'{method.upper()} Parameter Interaction Surface',
                scene=dict(
                    xaxis_title=param_names[0] if len(param_names) > 0 else 'Parameter 1',
                    yaxis_title=param_names[1] if len(param_names) > 1 else 'Parameter 2',
                    zaxis_title='Sensitivity Index'
                ),
                width=800,
                height=600
            )
            
            surface_file = self.directories['interactive_plots'] / f'{method}_surface_3d_{session_id}.html'
            fig_3d.write_html(str(surface_file))
            generated_files['surface_3d'] = str(surface_file)
        
        return generated_files
    
    def generate_network_visualizations(self, results: Dict[str, Any], 
                                      method: str, session_id: str) -> Dict[str, str]:
        """Generate network and correlation visualizations."""
        generated_files = {}
        
        if method == 'sobol':
            first_order = results.get('first_order', {})
            total_order = results.get('total_order', {})
        else:
            first_order = results.get('mu_star', {})
            total_order = results.get('sigma', {})
        
        if not first_order:
            return generated_files
        
        param_names = list(first_order.keys())
        first_values = [first_order[param]['index'] for param in param_names]
        total_values = [total_order[param]['index'] for param in param_names]
        
        # Create network diagram
        fig, ax = plt.subplots(figsize=(14, 10))
        
        # Calculate node positions in a circle
        n_params = len(param_names)
        angles = np.linspace(0, 2*np.pi, n_params, endpoint=False)
        x_pos = np.cos(angles)
        y_pos = np.sin(angles)
        
        # Node sizes based on total-order indices
        node_sizes = [val * 1000 for val in total_values]
        
        # Draw nodes
        for i, (param, x, y, size) in enumerate(zip(param_names, x_pos, y_pos, node_sizes)):
            # Color based on first-order index
            color_intensity = first_values[i] / max(first_values) if max(first_values) > 0 else 0
            color = plt.cm.RdYlBu_r(color_intensity)
            
            circle = plt.Circle((x, y), size/10000, color=color, alpha=0.7)
            ax.add_patch(circle)
            ax.text(x, y, param, ha='center', va='center', fontsize=8, fontweight='bold')
        
        # Draw edges based on interaction strength
        for i in range(n_params):
            for j in range(i+1, n_params):
                interaction_strength = abs(total_values[i] - first_values[i]) + abs(total_values[j] - first_values[j])
                if interaction_strength > 0.1:  # Threshold for drawing edges
                    ax.plot([x_pos[i], x_pos[j]], [y_pos[i], y_pos[j]], 
                           'k-', alpha=0.3, linewidth=interaction_strength*5)
        
        ax.set_xlim(-1.5, 1.5)
        ax.set_ylim(-1.5, 1.5)
        ax.set_aspect('equal')
        ax.set_title(f'{method.upper()} Parameter Interaction Network')
        ax.axis('off')
        
        # Add legend
        legend_elements = [
            plt.Circle((0, 0), 0.1, color=plt.cm.RdYlBu_r(0.2), label='Low Sensitivity'),
            plt.Circle((0, 0), 0.1, color=plt.cm.RdYlBu_r(0.8), label='High Sensitivity')
        ]
        ax.legend(handles=legend_elements, loc='upper right')
        
        file_path = self.directories['advanced_plots'] / f'{method}_network_diagram_{session_id}.png'
        plt.savefig(file_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        generated_files['network_diagram'] = str(file_path)
        
        # Create radar chart
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
        
        # Calculate angles for radar chart
        angles = np.linspace(0, 2*np.pi, len(param_names), endpoint=False).tolist()
        angles += angles[:1]  # Complete the circle
        
        first_values_radar = first_values + first_values[:1]
        total_values_radar = total_values + total_values[:1]
        
        ax.plot(angles, first_values_radar, 'o-', linewidth=2, label='First-Order', color=self.advanced_plotter.colors['primary'])
        ax.fill(angles, first_values_radar, alpha=0.25, color=self.advanced_plotter.colors['primary'])
        
        ax.plot(angles, total_values_radar, 'o-', linewidth=2, label='Total-Order', color=self.advanced_plotter.colors['secondary'])
        ax.fill(angles, total_values_radar, alpha=0.25, color=self.advanced_plotter.colors['secondary'])
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(param_names)
        ax.set_ylim(0, max(max(first_values), max(total_values)) * 1.1)
        ax.set_title(f'{method.upper()} Sensitivity Radar Chart', pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
        ax.grid(True)
        
        radar_file = self.directories['advanced_plots'] / f'{method}_radar_chart_{session_id}.png'
        plt.savefig(radar_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        generated_files['radar_chart'] = str(radar_file)
        
        return generated_files




