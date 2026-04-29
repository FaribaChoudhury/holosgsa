"""
Centralized Output Management for Holos GSA Tool

This module provides centralized output management to ensure all outputs
are organized in a single, structured directory regardless of how the tool is used.
"""

import os
import json
import shutil
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import pandas as pd


class OutputManager:
    """
    Centralized output management for the Holos GSA tool.
    
    This class ensures all outputs are organized in a single, structured directory
    and works consistently across CLI, examples, and programmatic usage.
    """
    
    def __init__(self, base_output_dir: str = "gsa_outputs"):
        """
        Initialize output manager.
        
        Args:
            base_output_dir: Base directory for all outputs
        """
        self.base_output_dir = Path(base_output_dir)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_dir = self.base_output_dir / f"gsa_session_{self.timestamp}"
        
        # Create directory structure
        self._create_directory_structure()
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Output manager initialized. Session directory: {self.session_dir}")
    
    def _create_directory_structure(self):
        """Create the standard directory structure for outputs."""
        directories = [
            "data",           # Raw data files (CSV, JSON)
            "plots",          # Static plots (PNG, PDF)
            "interactive",    # Interactive plots (HTML)
            "reports",        # Text reports and summaries
            "logs",           # Log files
            "temp",           # Temporary files (cleaned up after analysis)
            "farm_files",     # Generated farm.json files
            "emissions"       # Generated emissions.json files
        ]
        
        for directory in directories:
            (self.session_dir / directory).mkdir(parents=True, exist_ok=True)
    
    def get_session_dir(self) -> Path:
        """Get the current session directory."""
        return self.session_dir
    
    def get_data_dir(self) -> Path:
        """Get the data directory."""
        return self.session_dir / "data"
    
    def get_plots_dir(self) -> Path:
        """Get the plots directory."""
        return self.session_dir / "plots"
    
    def get_interactive_dir(self) -> Path:
        """Get the interactive plots directory."""
        return self.session_dir / "interactive"
    
    def get_reports_dir(self) -> Path:
        """Get the reports directory."""
        return self.session_dir / "reports"
    
    def get_logs_dir(self) -> Path:
        """Get the logs directory."""
        return self.session_dir / "logs"
    
    def get_temp_dir(self) -> Path:
        """Get the temporary files directory."""
        return self.session_dir / "temp"
    
    def get_farm_files_dir(self) -> Path:
        """Get the farm files directory."""
        return self.session_dir / "farm_files"
    
    def get_emissions_dir(self) -> Path:
        """Get the emissions files directory."""
        return self.session_dir / "emissions"
    
    def save_results(self, results: Dict[str, Any], filename: str = "gsa_results.json") -> Path:
        """
        Save GSA results to JSON file.
        
        Args:
            results: GSA analysis results
            filename: Output filename
            
        Returns:
            Path to saved file
        """
        file_path = self.get_data_dir() / filename
        
        # Convert numpy arrays to lists for JSON serialization
        serializable_results = self._make_json_serializable(results)
        
        with open(file_path, 'w') as f:
            json.dump(serializable_results, f, indent=2)
        
        self.logger.info(f"Results saved to: {file_path}")
        return file_path
    
    def save_csv(self, df: pd.DataFrame, filename: str = "gsa_data.csv") -> Path:
        """
        Save DataFrame to CSV file.
        
        Args:
            df: DataFrame to save
            filename: Output filename
            
        Returns:
            Path to saved file
        """
        file_path = self.get_data_dir() / filename
        df.to_csv(file_path, index=False)
        
        self.logger.info(f"CSV data saved to: {file_path}")
        return file_path
    
    def save_plot(self, fig, filename: str, interactive: bool = False) -> Path:
        """
        Save plot to appropriate directory.
        
        Args:
            fig: Matplotlib figure or Plotly figure
            filename: Output filename
            interactive: Whether this is an interactive plot
            
        Returns:
            Path to saved file
        """
        if interactive:
            file_path = self.get_interactive_dir() / filename
            if hasattr(fig, 'write_html'):
                fig.write_html(str(file_path))
            else:
                # Fallback for matplotlib figures
                file_path = self.get_plots_dir() / filename
                fig.savefig(file_path, dpi=300, bbox_inches='tight')
        else:
            file_path = self.get_plots_dir() / filename
            fig.savefig(file_path, dpi=300, bbox_inches='tight')
        
        self.logger.info(f"Plot saved to: {file_path}")
        return file_path
    
    def save_report(self, content: str, filename: str = "analysis_report.txt") -> Path:
        """
        Save text report.
        
        Args:
            content: Report content
            filename: Output filename
            
        Returns:
            Path to saved file
        """
        file_path = self.get_reports_dir() / filename
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        self.logger.info(f"Report saved to: {file_path}")
        return file_path
    
    def create_summary_report(self, results: Dict[str, Any], method: str, 
                            success_rate: float, n_samples: int) -> Path:
        """
        Create a comprehensive summary report.
        
        Args:
            results: GSA analysis results
            method: Analysis method used
            success_rate: Success rate of simulations
            n_samples: Number of samples
            
        Returns:
            Path to summary report
        """
        report_content = self._generate_summary_content(results, method, success_rate, n_samples)
        return self.save_report(report_content, f"{method}_summary_report.txt")
    
    def _generate_summary_content(self, results: Dict[str, Any], method: str, 
                                 success_rate: float, n_samples: int) -> str:
        """Generate summary report content."""
        content = []
        content.append("Holos Global Sensitivity Analysis Summary Report")
        content.append("=" * 60)
        content.append("")
        
        # Basic information
        content.append(f"Analysis Method: {method.upper()}")
        content.append(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        content.append(f"Output Metric: Total GHG Emissions (CO2e)")
        content.append(f"Number of Samples: {n_samples}")
        content.append(f"Success Rate: {success_rate:.1f}%")
        content.append("")
        
        # Parameter information
        if 'metadata' in results and 'parameter_names' in results['metadata']:
            content.append("Parameters Analyzed:")
            for i, param in enumerate(results['metadata']['parameter_names'], 1):
                content.append(f"  {i:2d}. {param}")
            content.append("")
        
        # Results summary
        if method.lower() == 'sobol':
            if 'first_order' in results:
                content.append("First-Order Sobol Indices:")
                content.append("-" * 40)
                for param, value in results['first_order'].items():
                    if isinstance(value, dict) and 'index' in value:
                        content.append(f"{param:<20}: {value['index']:.4f}")
                    else:
                        content.append(f"{param:<20}: {value:.4f}")
                content.append("")
            
            if 'total_order' in results:
                content.append("Total-Order Sobol Indices:")
                content.append("-" * 40)
                for param, value in results['total_order'].items():
                    if isinstance(value, dict) and 'index' in value:
                        content.append(f"{param:<20}: {value['index']:.4f}")
                    else:
                        content.append(f"{param:<20}: {value:.4f}")
                content.append("")
        
        elif method.lower() == 'morris':
            if 'mu' in results and 'sigma' in results:
                content.append("Morris Elementary Effects:")
                content.append("-" * 50)
                content.append(f"{'Parameter':<20} {'μ*':<10} {'σ':<10}")
                content.append("-" * 50)
                # Get parameter names from mu_star keys or use generic names
                param_names = list(results.get('mu_star', {}).keys()) if 'mu_star' in results else [f"param_{i}" for i in range(len(results['mu']))]
                for i, (param, mu, sigma) in enumerate(zip(
                    param_names, 
                    results['mu'], 
                    results['sigma']
                )):
                    # Handle both numeric and string values
                    mu_val = float(mu) if isinstance(mu, (int, float, str)) and str(mu).replace('.', '').replace('-', '').isdigit() else 0.0
                    sigma_val = float(sigma) if isinstance(sigma, (int, float, str)) and str(sigma).replace('.', '').replace('-', '').isdigit() else 0.0
                    content.append(f"{param:<20} {mu_val:<10.4f} {sigma_val:<10.4f}")
                content.append("")
        
        # File locations
        content.append("Output Files:")
        content.append("-" * 20)
        content.append(f"Session Directory: {self.session_dir}")
        content.append(f"Data Files: {self.get_data_dir()}")
        content.append(f"Plots: {self.get_plots_dir()}")
        content.append(f"Interactive Plots: {self.get_interactive_dir()}")
        content.append(f"Reports: {self.get_reports_dir()}")
        
        return "\n".join(content)
    
    def _make_json_serializable(self, obj):
        """Convert numpy arrays and other non-serializable objects to JSON-serializable format."""
        if isinstance(obj, dict):
            return {key: self._make_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._make_json_serializable(item) for item in obj]
        elif hasattr(obj, 'tolist'):  # numpy arrays
            return obj.tolist()
        elif hasattr(obj, 'item'):  # numpy scalars
            return obj.item()
        else:
            return obj
    
    def cleanup_temp_files(self):
        """Clean up temporary files."""
        temp_dir = self.get_temp_dir()
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
            temp_dir.mkdir(exist_ok=True)
            self.logger.info("Temporary files cleaned up")
    
    def create_index_html(self):
        """Create an index.html file for easy navigation of outputs."""
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Holos GSA Analysis Results</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
        .section {{ margin: 20px 0; }}
        .file-list {{ background-color: #f9f9f9; padding: 15px; border-radius: 5px; }}
        a {{ color: #0066cc; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Holos Global Sensitivity Analysis Results</h1>
        <p>Analysis completed on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p>Session Directory: {self.session_dir}</p>
    </div>
    
    <div class="section">
        <h2>Data Files</h2>
        <div class="file-list">
            {self._generate_file_links(self.get_data_dir())}
        </div>
    </div>
    
    <div class="section">
        <h2>Static Plots</h2>
        <div class="file-list">
            {self._generate_file_links(self.get_plots_dir())}
        </div>
    </div>
    
    <div class="section">
        <h2>Interactive Plots</h2>
        <div class="file-list">
            {self._generate_file_links(self.get_interactive_dir())}
        </div>
    </div>
    
    <div class="section">
        <h2>Reports</h2>
        <div class="file-list">
            {self._generate_file_links(self.get_reports_dir())}
        </div>
    </div>
</body>
</html>
        """
        
        index_file = self.session_dir / "index.html"
        with open(index_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        self.logger.info(f"Index HTML created: {index_file}")
        return index_file
    
    def _generate_file_links(self, directory: Path) -> str:
        """Generate HTML links for files in a directory."""
        if not directory.exists():
            return "<p>No files found</p>"
        
        files = list(directory.iterdir())
        if not files:
            return "<p>No files found</p>"
        
        links = []
        for file_path in sorted(files):
            if file_path.is_file():
                relative_path = file_path.relative_to(self.session_dir)
                links.append(f'<a href="{relative_path}">{file_path.name}</a>')
        
        return "<br>".join(links) if links else "<p>No files found</p>"
    
    @property
    def session_timestamp(self) -> str:
        """Get the session timestamp."""
        return self.timestamp
    
    def get_output_summary(self) -> Dict[str, Any]:
        """Get a summary of all outputs in the session."""
        summary = {
            "session_dir": str(self.session_dir),
            "timestamp": self.timestamp,
            "directories": {
                "data": len(list(self.get_data_dir().glob("*"))) if self.get_data_dir().exists() else 0,
                "plots": len(list(self.get_plots_dir().glob("*"))) if self.get_plots_dir().exists() else 0,
                "interactive": len(list(self.get_interactive_dir().glob("*"))) if self.get_interactive_dir().exists() else 0,
                "reports": len(list(self.get_reports_dir().glob("*"))) if self.get_reports_dir().exists() else 0,
            }
        }
        return summary




