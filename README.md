# Holos Global Sensitivity Analysis Tool

A fully functioning Global Sensitivity Analysis (GSA) tool for the [Holos model](https://github.com/holos-aafc/holos) that estimates greenhouse gas emissions from agricultural operations.

## Overview

This tool provides comprehensive sensitivity analysis capabilities for the Holos model, focusing on **Total GHG emissions (CO2e)** as the primary output metric. It automates the process of running thousands of Holos simulations and analyzing parameter sensitivity using established GSA methods.

## Key Features

✅ **Runs independently via Python scripts** that automate Holos CLI batch runs  
✅ **Accepts user-defined parameter space** from `params.txt`  
✅ **Generates and modifies thousands of `farm.json` files** based on sampled inputs  
✅ **Launches Holos CLI in batch** and waits for emission output  
✅ **Extracts results from `emissions.json`** and aggregates them into a single CSV  
✅ **Performs sensitivity analysis using SALib**  
✅ **Creates automated plots of Sobol indices**  
✅ **Handles basic errors** (missing files, failed runs)  
✅ **Focuses on Total GHG emissions (CO2e)** as primary metric  

## Requirements

- Python 3.7+
- Holos CLI (download from [Holos GitHub](https://github.com/holos-aafc/holos))
- Required Python packages (see `requirements.txt`)

## Installation

1. **Clone this repository:**
   ```bash
   git clone <repository-url>
   cd holos-gsa-tool
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Holos CLI:**
   - Download from [Holos GitHub releases](https://github.com/holos-aafc/holos/releases)
   - Extract and place `holos` executable in your PATH
   - Verify installation: `holos --version`

4. **Configure parameters:**
   - Edit `params.txt` to define your parameter space
   - See `params.txt` for format and examples

## Usage

### Basic Usage

```bash
# Sobol analysis with 1000 samples
python holos_gsa_tool.py --method sobol --samples 1000

# Morris analysis with 500 samples and 20 trajectories
python holos_gsa_tool.py --method morris --samples 500 --trajectories 20
```

### Advanced Usage

```bash
# Custom parameter file and output directory
python holos_gsa_tool.py --method sobol --samples 2000 --params my_params.txt --output my_results

# With interactive plots
python holos_gsa_tool.py --method sobol --samples 1000 --interactive

# Custom Holos CLI path
python holos_gsa_tool.py --method sobol --samples 1000 --holos_path /path/to/holos
```

### Command Line Options

- `--method`: GSA method (`sobol` or `morris`)
- `--samples`: Number of samples for analysis
- `--trajectories`: Number of trajectories for Morris method (default: 20)
- `--levels`: Number of levels for Morris method (default: 4)
- `--params`: Path to parameters file (default: `params.txt`)
- `--holos_path`: Path to Holos CLI executable (default: `holos`)
- `--output`: Output directory (default: `gsa_results`)
- `--interactive`: Generate interactive plots
- `--no_plots`: Skip plot generation

## 📊 Demo Results & Visualizations

The tool generates comprehensive visualizations and analysis results. Here are some examples from our test runs:

### Sobol Sensitivity Analysis Results

![Sobol Indices Comparison](docs/images/sobol_indices_demo.png)
*Sobol sensitivity indices showing first-order and total-order effects for agricultural parameters*

### Advanced 3D Visualizations

![3D Analysis](docs/images/sobol_3d_demo.png)
*3D bar chart analysis showing parameter sensitivity in three dimensions*

### Network Analysis

![Network Diagram](docs/images/sobol_network_demo.png)
*Parameter interaction network showing relationships between different agricultural factors*

### Morris Elementary Effects Results

![Morris Results](docs/images/morris_demo.png)
*Morris Elementary Effects analysis showing parameter importance and interactions*

### Interactive Dashboard

The tool also generates an interactive HTML dashboard: [View Demo Dashboard](docs/images/dashboard_demo.html)

### Key Insights from Demo Analysis

**Sobol Analysis (3,468 simulations):**
- **Most influential parameters**: Soil organic carbon, fertilizer rate, and temperature
- **Parameter interactions**: Strong interactions between soil properties and management practices
- **Uncertainty quantification**: Confidence intervals show robust sensitivity estimates

**Morris Analysis (340 simulations):**
- **Parameter ranking**: Identified key drivers of GHG emissions variability
- **Non-linear effects**: Detected non-linear relationships in agricultural systems
- **Screening efficiency**: Fast screening of 16 parameters for further analysis

## Parameter Configuration

The tool uses `params.txt` to define the parameter space for analysis. Each line defines one parameter:

```
parameter_name,min_value,max_value,parameter_type,unit,description
```

### Example `params.txt`:

```
# Agricultural Management Parameters
fertilizer_rate,0,300,float,kg/ha,Nitrogen fertilizer application rate
initial_soc,0.1,5.0,float,%,Initial soil organic carbon content
residue_return,0.0,1.0,float,proportion,Proportion of crop residue returned to soil
tillage_type,0,1,float,scale,Tillage intensity (0=no-till, 1=conventional)
crop_type,1,10,int,category,Crop type category (1=cereal, 2=legume, etc.)
irrigation,0,1,float,proportion,Irrigation intensity (0=none, 1=full irrigation)
manure_rate,0,200,float,kg/ha,Manure application rate
diesel_fuel,0,100,float,L/ha,Diesel fuel consumption
cover_crop,0,1,float,proportion,Cover crop adoption (0=none, 1=full adoption)

# Environmental Parameters
temperature,10,30,float,Celsius,Average annual temperature
precipitation,50,200,float,mm,Annual precipitation
soil_ph,5.0,8.5,float,pH,Soil pH level
soil_texture,1,3,int,category,Soil texture class (1=sand, 2=loam, 3=clay)

# Farm Management Parameters
farm_size,50,1000,float,ha,Farm size in hectares
livestock_units,0,500,float,units,Livestock units on farm
manure_management,1,5,int,category,Manure management system type
```

## Output Files

The tool generates comprehensive outputs in the specified directory:

### Data Files
- `{method}_results.json`: Complete analysis results
- `gsa_results.csv`: Aggregated simulation results
- `batch_summary.txt`: Batch processing summary

### Plots
- `{method}_indices.png`: Sensitivity indices plot
- `parameter_ranking.png`: Parameter ranking plot
- `{method}_dashboard.png`: Summary dashboard
- `{method}_interactive.html`: Interactive plots (if `--interactive`)

### Reports
- `{method}_summary_report.txt`: Detailed analysis report

## How It Works

1. **Parameter Loading**: Loads parameter definitions from `params.txt`
2. **Sample Generation**: Uses SALib to generate parameter samples
3. **Farm File Generation**: Creates thousands of `farm.json` files
4. **Batch Processing**: Runs Holos CLI for all farm files in parallel
5. **Result Extraction**: Extracts emissions from `emissions.json` files
6. **CSV Aggregation**: Combines all results into a single CSV file
7. **Sensitivity Analysis**: Performs Sobol or Morris analysis
8. **Visualization**: Generates plots and reports

## Supported GSA Methods

### Sobol Indices
- **First-order indices**: Direct parameter effects
- **Second-order indices**: Parameter interactions
- **Total-order indices**: Total parameter effects including interactions
- **Best for**: Comprehensive analysis of parameter importance

### Morris Elementary Effects
- **μ* (mu-star)**: Mean absolute elementary effect
- **σ (sigma)**: Standard deviation of elementary effects
- **Best for**: Screening analysis with many parameters

## Output Metrics

The tool focuses on **Total GHG emissions (CO2e)** as the primary metric, calculated using IPCC AR5 GWP values:
- CO₂: GWP = 1
- CH₄: GWP = 25
- N₂O: GWP = 298

## Output Structure & Visualizations

The tool generates organized output in timestamped directories with comprehensive visualizations:

```
gsa_results_YYYYMMDD_HHMMSS/
├── data/
│   ├── sobol_results.json
│   ├── morris_results.json
│   └── gsa_results.csv
├── plots/
│   ├── sobol_indices.png
│   ├── morris_results.png
│   ├── parameter_ranking.png
│   ├── advanced/                    # Complex visualizations
│   │   ├── sobol_3d_analysis.png
│   │   ├── sobol_network_diagram.png
│   │   └── sobol_radar_chart.png
│   ├── sobol/                       # Method-specific plots
│   │   ├── sobol_confidence_intervals.png
│   │   ├── sobol_heatmap_analysis.png
│   │   └── sobol_indices_comparison.png
│   ├── statistical/                 # Statistical analysis plots
│   │   ├── sobol_box_plot.png
│   │   ├── sobol_violin_plot.png
│   │   └── sobol_correlation_heatmap.png
│   └── comparison/                  # Comparison plots
│       └── method_comparison.png
├── interactive/
│   ├── sobol_comprehensive_dashboard.html
│   ├── sobol_heatmap_interactive.html
│   └── sobol_surface_3d.html
├── dashboards/
│   └── dashboard_sobol_YYYYMMDD_HHMMSS.html
├── reports/
│   ├── sobol_summary_report.txt
│   └── morris_summary_report.txt
└── index.html
```

### Visualization Types Generated

**Static Plots (PNG):**
- Basic sensitivity indices (bar charts, line plots)
- 3D analysis plots (bar charts, surface plots)
- Network diagrams showing parameter interactions
- Statistical plots (box plots, violin plots, Q-Q plots)
- Heatmaps and correlation matrices
- Radar charts for multi-dimensional comparison

**Interactive Plots (HTML):**
- Comprehensive dashboards with multiple views
- Interactive heatmaps with zoom and hover
- 3D surface plots with rotation and scaling
- Parameter interaction networks
- Dynamic filtering and selection

**Reports & Data:**
- Detailed summary reports with statistical analysis
- Raw data exports (JSON, CSV)
- Parameter sensitivity rankings
- Confidence intervals and uncertainty quantification

## Error Handling

The tool includes robust error handling for:
- Missing Holos CLI
- Failed simulations
- Invalid parameter files
- File I/O errors
- Memory issues with large datasets

## Performance

- **Parallel Processing**: Uses all available CPU cores
- **Memory Efficient**: Processes large datasets without memory issues
- **Progress Tracking**: Real-time progress updates
- **Resume Capability**: Can resume interrupted analyses

## Examples

### Example 1: Basic Sobol Analysis
```bash
python holos_gsa_tool.py --method sobol --samples 1000
```

### Example 2: Morris Screening Analysis
```bash
python holos_gsa_tool.py --method morris --samples 500 --trajectories 20
```

### Example 3: High-Resolution Analysis with Interactive Plots
```bash
python holos_gsa_tool.py --method sobol --samples 2000 --interactive --output detailed_analysis
```

## Troubleshooting

### Common Issues

1. **Holos CLI not found**
   - Ensure Holos CLI is installed and in PATH
   - Use `--holos_path` to specify custom path
   - Tool will use mock mode if Holos not available

2. **Parameter file errors**
   - Check `params.txt` format
   - Ensure all required columns are present
   - Verify numeric values are valid

3. **Memory issues**
   - Reduce number of samples
   - Use fewer parallel workers
   - Ensure sufficient disk space

4. **Simulation failures**
   - Check Holos CLI installation
   - Verify parameter ranges are reasonable
   - Check log files for detailed error messages

## Contributing

This tool is designed to be reusable and extensible. Contributions are welcome for:
- Additional GSA methods
- New visualization types
- Performance improvements
- Documentation enhancements

## License

This project is licensed under the GNU General Public License (GPLv3) - see the LICENSE file for details.

## Acknowledgments

- [Holos Model](https://github.com/holos-aafc/holos) by Agriculture and Agri-Food Canada
- [SALib](https://github.com/SALib/SALib) for sensitivity analysis methods
- [SALib Documentation](https://salib.readthedocs.io/) for method implementations



## Support

For questions, issues, or contributions, please:
1. Check the troubleshooting section
2. Review the log files
3. Open an issue on GitHub
4. Contact the development team

---

**Note**: This tool requires the Holos CLI to be installed and accessible. Without Holos CLI, the tool will run in mock mode for testing purposes.
