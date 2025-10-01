import pandas as pd
import numpy as np
import json
from typing import List, Dict


class ChartService:
    """Service for generating chart configurations for the frontend."""

    @staticmethod
    def generate_all_charts(df: pd.DataFrame, data_profile: dict, outliers: dict, correlation: dict) -> dict:
        """
        Generate all chart configurations.
        
        Args:
            df: pandas DataFrame
            data_profile: Data profile dictionary
            outliers: Outliers detection results
            correlation: Correlation analysis results
            
        Returns:
            Dictionary with all chart configurations
        """
        charts = {}
        
        # 1. Data quality overview (bar chart)
        charts["data_quality"] = ChartService._create_data_quality_chart(data_profile)
        
        # 2. Missing values chart
        charts["missing_values"] = ChartService._create_missing_values_chart(data_profile)
        
        # 3. Column types distribution
        charts["column_types"] = ChartService._create_column_types_chart(data_profile)
        
        # 4. Numeric distributions (histograms for top numeric columns)
        charts["distributions"] = ChartService._create_distribution_charts(df, data_profile)
        
        # 5. Correlation heatmap data
        if correlation and "matrix" in correlation:
            charts["correlation"] = ChartService._create_correlation_chart(correlation)
        
        # 6. Outliers summary
        if outliers:
            charts["outliers"] = ChartService._create_outliers_chart(outliers)
        
        return charts

    @staticmethod
    def _create_data_quality_chart(data_profile: dict) -> dict:
        """Create data quality overview chart."""
        columns = data_profile['columns']
        
        complete_cols = sum(1 for col in columns if col['missing'] == 0)
        incomplete_cols = len(columns) - complete_cols
        
        return {
            "type": "bar",
            "title": "Data Quality Overview",
            "data": [
                {"category": "Complete Columns", "value": complete_cols},
                {"category": "Columns with Missing Values", "value": incomplete_cols}
            ]
        }

    @staticmethod
    def _create_missing_values_chart(data_profile: dict) -> dict:
        """Create missing values chart."""
        columns = data_profile['columns']
        
        # Get columns with missing values
        cols_with_missing = [
            {"column": col['name'], "missing": col['missing']}
            for col in columns if col['missing'] > 0
        ]
        
        # Sort by missing count and take top 10
        cols_with_missing.sort(key=lambda x: x['missing'], reverse=True)
        cols_with_missing = cols_with_missing[:10]
        
        return {
            "type": "bar",
            "title": "Missing Values by Column",
            "data": cols_with_missing,
            "message": "No missing values found" if not cols_with_missing else None
        }

    @staticmethod
    def _create_column_types_chart(data_profile: dict) -> dict:
        """Create column types distribution chart."""
        columns = data_profile['columns']
        
        type_counts = {}
        for col in columns:
            dtype = col['dtype']
            # Simplify dtype names
            if 'int' in dtype or 'float' in dtype:
                dtype = 'Numeric'
            elif 'object' in dtype or 'string' in dtype:
                dtype = 'Text'
            elif 'datetime' in dtype:
                dtype = 'DateTime'
            else:
                dtype = 'Other'
            
            type_counts[dtype] = type_counts.get(dtype, 0) + 1
        
        return {
            "type": "pie",
            "title": "Column Types Distribution",
            "data": [
                {"name": dtype, "value": count}
                for dtype, count in type_counts.items()
            ]
        }

    @staticmethod
    def _create_distribution_charts(df: pd.DataFrame, data_profile: dict) -> list:
        """Create distribution charts for numeric columns."""
        numeric_cols = [
            col for col in data_profile['columns']
            if col['dtype'] in ['int64', 'float64']
        ]
        
        # Limit to top 5 numeric columns
        numeric_cols = numeric_cols[:5]
        
        distributions = []
        
        for col_info in numeric_cols:
            col_name = col_info['name']
            
            try:
                # Create histogram data, ensuring no NaN values
                col_data = df[col_name].dropna()
                
                # Skip if no valid data
                if len(col_data) == 0:
                    continue
                
                hist_data, bin_edges = np.histogram(col_data, bins=20)
                
                # Create bins labels, ensuring no NaN values in labels
                bins = []
                for i in range(len(hist_data)):
                    bin_start = bin_edges[i]
                    bin_end = bin_edges[i+1]
                    
                    # Skip if bin edges contain NaN
                    if np.isnan(bin_start) or np.isnan(bin_end):
                        continue
                        
                    bin_label = f"{bin_start:.2f}-{bin_end:.2f}"
                    bins.append({
                        "bin": bin_label,
                        "count": int(hist_data[i])
                    })
                
                # Only add if we have valid bins
                if bins:
                    distributions.append({
                        "type": "histogram",
                        "title": f"Distribution of {col_name}",
                        "column": col_name,
                        "data": bins,
                        "stats": col_info.get('stats', {})
                    })
            except Exception as e:
                print(f"Error creating distribution for {col_name}: {str(e)}")
                continue
        
        return distributions

    @staticmethod
    def _create_correlation_chart(correlation: dict) -> dict:
        """Create correlation heatmap chart configuration."""
        return {
            "type": "heatmap",
            "title": "Correlation Matrix",
            "columns": correlation.get('columns', []),
            "data": correlation.get('matrix', []),
            "strong_correlations": correlation.get('strong_correlations', [])
        }

    @staticmethod
    def _create_outliers_chart(outliers: dict) -> dict:
        """Create outliers summary chart."""
        data = [
            {
                "column": col,
                "count": info['count'],
                "percentage": round(info['percentage'], 2)
            }
            for col, info in outliers.items()
        ]
        
        # Sort by count
        data.sort(key=lambda x: x['count'], reverse=True)
        
        return {
            "type": "bar",
            "title": "Outliers by Column",
            "data": data[:10]  # Top 10 columns with most outliers
        }


