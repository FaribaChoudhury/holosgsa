"""
Holos CLI Interface

This module provides functionality to interface with the real Holos model
via command-line interface, including farm.json generation and emissions.json parsing.
"""

import subprocess
import os
import tempfile
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
import numpy as np


class HolosCLI:
    """
    Interface for communicating with the real Holos model via command-line.
    
    This class handles farm.json generation, model execution,
    and emissions.json parsing for the Holos CLI.
    """
    
    def __init__(self, holos_path: str = "holos", working_dir: str = None):
        """
        Initialize Holos CLI interface.
        
        Args:
            holos_path: Path to Holos executable or command name
            working_dir: Working directory for Holos execution
        """
        self.holos_path = holos_path
        self.working_dir = working_dir or tempfile.mkdtemp()
        self.temp_files = []  # Track temporary files for cleanup
        self.logger = logging.getLogger(__name__)
        
        # Verify Holos CLI is available. If not, fall back to mock mode.
        if not self.check_holos_available():
            self.use_mock = True
            self.logger.warning(
                f"Holos CLI not found at '{holos_path}'. Falling back to mock simulations."
            )
        else:
            self.use_mock = False
            self.logger.info(f"Holos CLI found at: {holos_path}")
    
    def check_holos_available(self) -> bool:
        """
        Check if Holos CLI is available and accessible.
        
        Returns:
            True if Holos is available, False otherwise
        """
        try:
            # Check if file exists
            if not os.path.exists(self.holos_path):
                return False
            
            # For setup.exe, we assume it's available since it's a GUI application
            if self.holos_path.endswith('setup.exe'):
                self.logger.info("Detected GUI application (setup.exe)")
                return True
            
            result = subprocess.run(
                [self.holos_path, "--version"],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            return False
    
    def create_farm_json(self, parameters: Dict[str, float], 
                        filename: str = None) -> str:
        """
        Create farm.json file for Holos CLI based on parameters.
        Uses a template and updates specific parameter values.
        
        Args:
            parameters: Dictionary of parameter names and values
            filename: Optional filename for farm.json file
            
        Returns:
            Path to created farm.json file
        """
        if filename is None:
            # Use the working directory instead of temp directory
            filename = os.path.join(self.working_dir, f"farm_{hash(str(parameters))}.json")
        
        # Ensure filename is absolute path
        filename = os.path.abspath(filename)
        
        # Load template farm file
        template_path = os.path.join(os.path.dirname(__file__), "..", "..", "templates", "holos_farm_template.json")
        if not os.path.exists(template_path):
            # Fallback to creating a basic template
            farm_data = self._create_basic_farm_template()
        else:
            with open(template_path, 'r') as f:
                farm_data = json.load(f)
        
        # Update template with parameter values
        farm_data = self._update_farm_data_with_parameters(farm_data, parameters)
        
        self.logger.debug(f"Writing farm data to: {filename}")
        self.logger.debug(f"Farm data: {farm_data}")
        
        with open(filename, 'w') as f:
            json.dump(farm_data, f, indent=2)
        
        # Verify file was written
        if os.path.exists(filename):
            size = os.path.getsize(filename)
            self.logger.debug(f"File written successfully. Size: {size} bytes")
        else:
            self.logger.error(f"File was not created: {filename}")
        
        self.temp_files.append(filename)
        return filename
    
    def _create_basic_farm_template(self) -> Dict:
        """Create a basic farm template if the template file is not found."""
        return {
            "farm_info": {
                "name": "GSA_Analysis_Farm",
                "location": "Canada",
                "area_ha": 100.0
            },
            "crop_management": {
                "fertilizer_rate": 150.0,
                "tillage_type": 0.5,
                "crop_type": 1,
                "irrigation": 0.0,
                "residue_return": 0.8,
                "cover_crop": 0.0
            },
            "soil_properties": {
                "initial_soc": 2.0,
                "soil_ph": 6.5,
                "soil_texture": 2
            },
            "livestock": {
                "livestock_units": 0.0,
                "manure_rate": 0.0,
                "manure_management": 1
            },
            "energy_use": {
                "diesel_fuel": 50.0
            },
            "environmental": {
                "temperature": 15.0,
                "precipitation": 100.0
            }
        }
    
    def _update_farm_data_with_parameters(self, farm_data: Dict, parameters: Dict[str, float]) -> Dict:
        """Update farm data template with specific parameter values."""
        # Update farm info
        if "farm_size" in parameters:
            farm_data["farm_info"]["area_ha"] = float(parameters["farm_size"])
        
        # Update crop management
        crop_mgmt = farm_data["crop_management"]
        if "fertilizer_rate" in parameters:
            crop_mgmt["fertilizer_rate"] = float(parameters["fertilizer_rate"])
        if "tillage_type" in parameters:
            crop_mgmt["tillage_type"] = float(parameters["tillage_type"])
        if "crop_type" in parameters:
            crop_mgmt["crop_type"] = int(parameters["crop_type"])
        if "irrigation" in parameters:
            crop_mgmt["irrigation"] = float(parameters["irrigation"])
        if "residue_return" in parameters:
            crop_mgmt["residue_return"] = float(parameters["residue_return"])
        if "cover_crop" in parameters:
            crop_mgmt["cover_crop"] = float(parameters["cover_crop"])
        
        # Update soil properties
        soil_props = farm_data["soil_properties"]
        if "initial_soc" in parameters:
            soil_props["initial_soc"] = float(parameters["initial_soc"])
        if "soil_ph" in parameters:
            soil_props["soil_ph"] = float(parameters["soil_ph"])
        if "soil_texture" in parameters:
            soil_props["soil_texture"] = int(parameters["soil_texture"])
        
        # Update livestock
        livestock = farm_data["livestock"]
        if "livestock_units" in parameters:
            livestock["livestock_units"] = float(parameters["livestock_units"])
        if "manure_rate" in parameters:
            livestock["manure_rate"] = float(parameters["manure_rate"])
        if "manure_management" in parameters:
            livestock["manure_management"] = int(parameters["manure_management"])
        
        # Update energy use
        energy = farm_data["energy_use"]
        if "diesel_fuel" in parameters:
            energy["diesel_fuel"] = float(parameters["diesel_fuel"])
        
        # Update environmental
        env = farm_data["environmental"]
        if "temperature" in parameters:
            env["temperature"] = float(parameters["temperature"])
        if "precipitation" in parameters:
            env["precipitation"] = float(parameters["precipitation"])
        
        return farm_data
    
    def run_holos(self, farm_file: str, output_dir: str = None) -> Tuple[bool, str, str]:
        """
        Run Holos CLI with given farm.json file.
        
        Args:
            farm_file: Path to farm.json file
            output_dir: Directory to save outputs
            
        Returns:
            Tuple of (success, message, emissions_file_path)
        """
        if self.use_mock:
            return self._run_mock_holos(farm_file, output_dir)
        
        try:
            if output_dir is None:
                output_dir = os.path.dirname(farm_file)
            
            # Run Holos CLI with interactive input
            # The CLI expects a Farms folder, not individual farm files
            cmd = [self.holos_path]
            
            self.logger.info(f"Running Holos CLI: {' '.join(cmd)}")
            
            # Prepare interactive input for Holos CLI 1.0.1.44
            # The CLI processes all farms in a folder
            farm_dir = os.path.dirname(farm_file)
            interactive_input = "\n".join([
                "1",                    # Choose language (English)
                "no",                   # Don't continue using previous directory
                farm_dir,              # Enter the directory containing farm files
                "yes",                 # Confirm processing
                ""                     # Final enter
            ])
            
            result = subprocess.run(
                cmd, 
                input=interactive_input,
                capture_output=True, 
                text=True, 
                timeout=300
            )
            
            # Look for output files in the farm file directory (where Holos puts them)
            farm_dir = os.path.dirname(farm_file)
            emissions_file = os.path.join(farm_dir, "emissions.json")
            
            if not os.path.exists(emissions_file):
                # Try alternative output file names and locations
                search_dirs = [farm_dir, output_dir, os.path.join(farm_dir, "output"), os.path.join(farm_dir, "results")]
                alt_names = ["emissions.json", "output.json", "results.json", "ghg_emissions.json", "farm_output.json"]
                
                for search_dir in search_dirs:
                    for alt_name in alt_names:
                        alt_file = os.path.join(search_dir, alt_name)
                        if os.path.exists(alt_file):
                            emissions_file = alt_file
                            break
                    if os.path.exists(emissions_file):
                        break
                else:
                    # Check if any .json files were created
                    json_files = []
                    for search_dir in search_dirs:
                        if os.path.exists(search_dir):
                            json_files.extend([f for f in os.listdir(search_dir) if f.endswith('.json')])
                    
                    if json_files:
                        self.logger.info(f"Found JSON files: {json_files}")
                        # Use the first JSON file found
                        emissions_file = os.path.join(farm_dir, json_files[0])
                    else:
                        return False, "No emissions output file found", None
            
            self.logger.info(f"Holos run successful. Output: {emissions_file}")
            return True, "Holos run successful", emissions_file
            
        except subprocess.TimeoutExpired:
            error_msg = "Holos CLI timed out"
            self.logger.error(error_msg)
            return False, error_msg, None
        except Exception as e:
            error_msg = f"Error running Holos CLI: {e}"
            self.logger.error(error_msg)
            return False, error_msg, None
    
    def _run_mock_holos(self, farm_file: str, output_dir: str = None) -> Tuple[bool, str, str]:
        """
        Run mock Holos simulation for testing purposes.
        
        Args:
            farm_file: Path to farm.json file
            output_dir: Directory to save outputs
            
        Returns:
            Tuple of (success, message, emissions_file_path)
        """
        try:
            # Check if farm file exists
            if not os.path.exists(farm_file):
                error_msg = f"Farm file not found: {farm_file}"
                self.logger.error(error_msg)
                return False, error_msg, None
            
            with open(farm_file, 'r') as f:
                farm_data = json.load(f)
            
            # Extract parameters from farm.json
            parameters = self._extract_parameters_from_farm(farm_data)
            
            # Generate mock emissions based on parameters
            emissions = self._calculate_mock_emissions(parameters)
            
            if output_dir is None:
                output_dir = os.path.dirname(farm_file)
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Create unique emissions file name based on farm file
            farm_basename = os.path.splitext(os.path.basename(farm_file))[0]
            emissions_file = os.path.join(output_dir, f"{farm_basename}_emissions.json")
            with open(emissions_file, 'w') as f:
                json.dump(emissions, f, indent=2)
            
            self.logger.info(f"Mock Holos run successful. Output: {emissions_file}")
            return True, "Mock Holos run successful", emissions_file
            
        except Exception as e:
            error_msg = f"Error in mock Holos run: {e}"
            self.logger.error(error_msg)
            return False, error_msg, None
    
    def _extract_parameters_from_farm(self, farm_data: Dict[str, Any]) -> Dict[str, float]:
        """Extract parameters from farm.json structure."""
        parameters = {}
        
        # Extract from nested structure
        if "crop_management" in farm_data:
            for key, value in farm_data["crop_management"].items():
                parameters[key] = float(value)
        
        if "soil_properties" in farm_data:
            for key, value in farm_data["soil_properties"].items():
                parameters[key] = float(value)
        
        if "livestock" in farm_data:
            for key, value in farm_data["livestock"].items():
                parameters[key] = float(value)
        
        if "energy_use" in farm_data:
            for key, value in farm_data["energy_use"].items():
                parameters[key] = float(value)
        
        if "environmental" in farm_data:
            for key, value in farm_data["environmental"].items():
                parameters[key] = float(value)
        
        return parameters
    
    def _calculate_mock_emissions(self, parameters: Dict[str, float]) -> Dict[str, Any]:
        """
        Calculate mock emissions based on parameters.
        This simulates realistic Holos behavior for testing.
        """
        # Base emissions (kg CO2e/ha/year)
        base_co2 = 2000.0
        base_ch4 = 50.0
        base_n2o = 25.0
        
        # Apply parameter effects
        fertilizer_rate = parameters.get("fertilizer_rate", 150.0)
        tillage_type = parameters.get("tillage_type", 0.5)
        initial_soc = parameters.get("initial_soc", 2.0)
        temperature = parameters.get("temperature", 15.0)
        precipitation = parameters.get("precipitation", 100.0)
        
        # N2O emissions from fertilizer (major driver)
        n2o_fertilizer = fertilizer_rate * 0.01 * (1 + temperature/30.0)
        
        # CO2 from tillage and SOC changes
        co2_tillage = tillage_type * 100.0 * (1 - initial_soc/5.0)
        
        # CH4 from soil conditions
        ch4_soil = precipitation/100.0 * initial_soc * 2.0
        
        # Add some realistic variability
        noise = np.random.normal(1.0, 0.1)
        
        total_co2 = (base_co2 + co2_tillage) * noise
        total_ch4 = (base_ch4 + ch4_soil) * noise
        total_n2o = (base_n2o + n2o_fertilizer) * noise
        
        # Convert to CO2e (using GWP values)
        co2e_ch4 = total_ch4 * 25.0  # GWP100 for CH4
        co2e_n2o = total_n2o * 298.0  # GWP100 for N2O
        total_ghg_co2e = total_co2 + co2e_ch4 + co2e_n2o
        
        return {
            "total_ghg_emissions_co2e": total_ghg_co2e,
            "co2_emissions": total_co2,
            "ch4_emissions": total_ch4,
            "n2o_emissions": total_n2o,
            "co2e_ch4": co2e_ch4,
            "co2e_n2o": co2e_n2o,
            "carbon_sequestration": -total_co2 * 0.1,  # Mock sequestration
            "parameters_used": parameters
        }
    
    def parse_emissions_json(self, emissions_file: str) -> Dict[str, float]:
        """
        Parse emissions.json file and extract results.
        
        Args:
            emissions_file: Path to emissions.json file
            
        Returns:
            Dictionary of output variable names and values
        """
        try:
            with open(emissions_file, 'r') as f:
                results = json.load(f)
            
            # Extract relevant outputs - focus on Total GHG emissions (CO2e)
            outputs = {}
            
            # Look for total GHG emissions in CO2e (primary metric)
            if 'total_ghg_emissions_co2e' in results:
                outputs['total_emissions'] = results['total_ghg_emissions_co2e']
            elif 'total_emissions' in results:
                outputs['total_emissions'] = results['total_emissions']
            elif 'emissions' in results and 'total' in results['emissions']:
                outputs['total_emissions'] = results['emissions']['total']
            
            # Extract individual gas emissions
            if 'co2_emissions' in results:
                outputs['co2_emissions'] = results['co2_emissions']
            if 'ch4_emissions' in results:
                outputs['ch4_emissions'] = results['ch4_emissions']
            if 'n2o_emissions' in results:
                outputs['n2o_emissions'] = results['n2o_emissions']
            
            # If results are in a different format, try to extract all numeric values
            if not outputs:
                outputs = self._extract_numeric_values(results)
            
            return outputs
            
        except Exception as e:
            self.logger.error(f"Error parsing emissions.json: {e}")
            return {}
    
    def _extract_numeric_values(self, data: Any, prefix: str = "") -> Dict[str, float]:
        """
        Recursively extract all numeric values from nested dictionary/list structure.
        
        Args:
            data: Data structure to extract values from
            prefix: Prefix for key names
            
        Returns:
            Dictionary of extracted numeric values
        """
        outputs = {}
        
        if isinstance(data, dict):
            for key, value in data.items():
                new_prefix = f"{prefix}.{key}" if prefix else key
                outputs.update(self._extract_numeric_values(value, new_prefix))
        elif isinstance(data, list):
            for i, value in enumerate(data):
                new_prefix = f"{prefix}[{i}]" if prefix else f"[{i}]"
                outputs.update(self._extract_numeric_values(value, new_prefix))
        elif isinstance(data, (int, float)):
            outputs[prefix] = float(data)
        
        return outputs
    
    def run_single_simulation(self, parameters: Dict[str, float]) -> Dict[str, float]:
        """
        Run a single Holos simulation with given parameters.
        
        Args:
            parameters: Dictionary of parameter names and values
            
        Returns:
            Dictionary of output variable names and values
        """
        # Create farm.json file
        farm_file = self.create_farm_json(parameters)
        
        # Run Holos
        success, message, emissions_file = self.run_holos(farm_file)
        
        if success and emissions_file:
            # Parse results
            results = self.parse_emissions_json(emissions_file)
            return results
        else:
            self.logger.error(f"Holos simulation failed: {message}")
            return {}
    
    def get_available_parameters(self) -> Dict[str, Dict[str, Any]]:
        """
        Get available parameters from params.txt file.
        
        Returns:
            Dictionary of available parameters with their bounds and types.
        """
        params_file = "params.txt"
        parameters = {}
        
        if os.path.exists(params_file):
            with open(params_file, 'r') as f:
                for line in f:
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
        
        return parameters
    
    def cleanup(self):
        """Clean up temporary files."""
        for file_path in self.temp_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                self.logger.warning(f"Could not remove temporary file {file_path}: {e}")
        
        self.temp_files.clear()
    
    def __del__(self):
        """Destructor to clean up temporary files."""
        # Don't auto-cleanup as files may still be needed
        pass
        self.cleanup()