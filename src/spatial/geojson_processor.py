"""
GeoJSON Data Processing

This module provides functionality for processing GeoJSON files,
particularly soil landscapes data for agricultural modeling.
"""

import json
import geopandas as gpd
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import os


class GeoJSONProcessor:
    """
    Processor for GeoJSON files containing spatial data.
    
    This class handles loading, processing, and extracting information
    from GeoJSON files, particularly soil landscapes data.
    """
    
    def __init__(self, geojson_path: str):
        """
        Initialize GeoJSON processor.
        
        Args:
            geojson_path: Path to GeoJSON file
        """
        self.geojson_path = geojson_path
        self.gdf = None
        self.metadata = {}
        
    def load_data(self) -> bool:
        """
        Load GeoJSON data into GeoDataFrame.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.gdf = gpd.read_file(self.geojson_path)
            self.metadata = {
                'crs': self.gdf.crs,
                'bounds': self.gdf.total_bounds,
                'n_features': len(self.gdf),
                'columns': list(self.gdf.columns)
            }
            return True
        except Exception as e:
            print(f"Error loading GeoJSON file: {e}")
            return False
    
    def get_feature_properties(self) -> pd.DataFrame:
        """
        Get properties of all features as DataFrame.
        
        Returns:
            DataFrame containing feature properties
        """
        if self.gdf is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        return self.gdf.drop('geometry', axis=1)
    
    def get_spatial_statistics(self) -> Dict[str, Any]:
        """
        Calculate spatial statistics for the dataset.
        
        Returns:
            Dictionary containing spatial statistics
        """
        if self.gdf is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        stats = {
            'total_area': self.gdf.geometry.area.sum(),
            'mean_area': self.gdf.geometry.area.mean(),
            'std_area': self.gdf.geometry.area.std(),
            'min_area': self.gdf.geometry.area.min(),
            'max_area': self.gdf.geometry.area.max(),
            'bounds': {
                'minx': self.gdf.bounds.minx.min(),
                'miny': self.gdf.bounds.miny.min(),
                'maxx': self.gdf.bounds.maxx.max(),
                'maxy': self.gdf.bounds.maxy.max()
            }
        }
        
        return stats
    
    def filter_by_area(self, min_area: float = None, max_area: float = None) -> gpd.GeoDataFrame:
        """
        Filter features by area.
        
        Args:
            min_area: Minimum area threshold
            max_area: Maximum area threshold
            
        Returns:
            Filtered GeoDataFrame
        """
        if self.gdf is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        filtered = self.gdf.copy()
        
        if min_area is not None:
            filtered = filtered[filtered.geometry.area >= min_area]
        
        if max_area is not None:
            filtered = filtered[filtered.geometry.area <= max_area]
        
        return filtered
    
    def get_property_statistics(self, property_name: str) -> Dict[str, Any]:
        """
        Calculate statistics for a specific property.
        
        Args:
            property_name: Name of the property column
            
        Returns:
            Dictionary containing property statistics
        """
        if self.gdf is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        if property_name not in self.gdf.columns:
            raise ValueError(f"Property '{property_name}' not found in data")
        
        property_data = self.gdf[property_name]
        
        stats = {
            'count': property_data.count(),
            'mean': property_data.mean(),
            'std': property_data.std(),
            'min': property_data.min(),
            'max': property_data.max(),
            'unique_values': property_data.nunique()
        }
        
        return stats
    
    def sample_features(self, n_samples: int, random_state: int = None) -> gpd.GeoDataFrame:
        """
        Randomly sample features from the dataset.
        
        Args:
            n_samples: Number of features to sample
            random_state: Random seed for reproducibility
            
        Returns:
            Sampled GeoDataFrame
        """
        if self.gdf is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        if n_samples >= len(self.gdf):
            return self.gdf.copy()
        
        return self.gdf.sample(n=n_samples, random_state=random_state)
    
    def get_features_in_bounds(self, bounds: Tuple[float, float, float, float]) -> gpd.GeoDataFrame:
        """
        Get features within specified bounds.
        
        Args:
            bounds: Tuple of (minx, miny, maxx, maxy)
            
        Returns:
            GeoDataFrame containing features within bounds
        """
        if self.gdf is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        minx, miny, maxx, maxy = bounds
        bbox = gpd.GeoDataFrame([1], geometry=[gpd.points_from_xy([minx, maxx], [miny, maxy])], crs=self.gdf.crs)
        bbox = bbox.geometry.unary_union
        
        return self.gdf[self.gdf.geometry.intersects(bbox)]
    
    def export_to_csv(self, output_path: str, include_geometry: bool = False) -> bool:
        """
        Export data to CSV file.
        
        Args:
            output_path: Path for output CSV file
            include_geometry: Whether to include geometry information
            
        Returns:
            True if successful, False otherwise
        """
        if self.gdf is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        try:
            if include_geometry:
                # Convert geometry to WKT (Well-Known Text) format
                df = self.gdf.copy()
                df['geometry_wkt'] = df.geometry.to_wkt()
                df = df.drop('geometry', axis=1)
            else:
                df = self.gdf.drop('geometry', axis=1)
            
            df.to_csv(output_path, index=False)
            return True
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
    
    def get_summary(self) -> str:
        """
        Get text summary of the GeoJSON data.
        
        Returns:
            Formatted string summary
        """
        if self.gdf is None:
            return "No data loaded."
        
        summary = f"GeoJSON Data Summary\n"
        summary += f"File: {os.path.basename(self.geojson_path)}\n"
        summary += f"Number of features: {self.metadata['n_features']}\n"
        summary += f"CRS: {self.metadata['crs']}\n"
        summary += f"Columns: {', '.join(self.metadata['columns'])}\n"
        
        # Spatial statistics
        spatial_stats = self.get_spatial_statistics()
        summary += f"\nSpatial Statistics:\n"
        summary += f"  Total area: {spatial_stats['total_area']:.2f} square units\n"
        summary += f"  Mean area: {spatial_stats['mean_area']:.2f} square units\n"
        summary += f"  Area range: {spatial_stats['min_area']:.2f} - {spatial_stats['max_area']:.2f}\n"
        
        return summary
