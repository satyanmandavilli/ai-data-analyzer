import pandas as pd
import numpy as np
import re
from typing import Dict, List, Tuple, Any
import json


class ValidationService:
    """Service for data validation and schema correction using AI and rule-based methods."""

    @staticmethod
    def validate_data_structure(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate if the data is properly structured for analysis.
        
        Args:
            df: pandas DataFrame to validate
            
        Returns:
            Dictionary with validation results and recommendations
        """
        validation_result = {
            "is_structured": True,
            "issues": [],
            "recommendations": [],
            "schema_issues": [],
            "data_quality_score": 100
        }
        
        # Check if DataFrame is empty
        if df.empty:
            validation_result["is_structured"] = False
            validation_result["issues"].append("Dataset is empty")
            validation_result["data_quality_score"] = 0
            return validation_result
        
        # Check for proper column names
        if df.columns.tolist() == list(range(len(df.columns))):
            validation_result["is_structured"] = False
            validation_result["issues"].append("No column headers detected")
            validation_result["schema_issues"].append("missing_headers")
        
        # Check for mixed data types in columns
        mixed_type_columns = []
        for col in df.columns:
            if df[col].dtype == 'object':
                # Check if column contains mixed types
                sample_values = df[col].dropna().head(10)
                if len(sample_values) > 0:
                    types = set(type(val).__name__ for val in sample_values)
                    if len(types) > 1:
                        mixed_type_columns.append(col)
        
        if mixed_type_columns:
            validation_result["issues"].append(f"Mixed data types in columns: {', '.join(str(col) for col in mixed_type_columns)}")
            validation_result["schema_issues"].append("mixed_types")
            validation_result["data_quality_score"] -= 20
        
        # Check for excessive missing values
        missing_threshold = 0.8  # 80% missing
        high_missing_cols = []
        for col in df.columns:
            missing_ratio = df[col].isna().sum() / len(df)
            if missing_ratio > missing_threshold:
                high_missing_cols.append(col)
        
        if high_missing_cols:
            validation_result["issues"].append(f"Columns with >80% missing values: {', '.join(str(col) for col in high_missing_cols)}")
            validation_result["schema_issues"].append("high_missing")
            validation_result["data_quality_score"] -= 15
        
        # Check for duplicate columns
        duplicate_cols = df.columns[df.columns.duplicated()].tolist()
        if duplicate_cols:
            validation_result["issues"].append(f"Duplicate column names: {', '.join(str(col) for col in duplicate_cols)}")
            validation_result["schema_issues"].append("duplicate_columns")
            validation_result["data_quality_score"] -= 10
        
        # Check for completely empty rows
        empty_rows = df.isnull().all(axis=1).sum()
        if empty_rows > 0:
            validation_result["issues"].append(f"{empty_rows} completely empty rows detected")
            validation_result["data_quality_score"] -= 5
        
        # Check for potential header rows in data
        potential_headers = ValidationService._detect_header_rows(df)
        if potential_headers:
            validation_result["issues"].append("Potential header rows found in data")
            validation_result["schema_issues"].append("header_in_data")
            validation_result["data_quality_score"] -= 15
        
        # Check for garbage values
        garbage_columns = ValidationService._detect_garbage_values(df)
        if garbage_columns:
            validation_result["issues"].append(f"Garbage values detected in columns: {', '.join(str(col) for col in garbage_columns)}")
            validation_result["schema_issues"].append("garbage_values")
            validation_result["data_quality_score"] -= 25
        
        # Determine if data is structured
        if validation_result["schema_issues"] or validation_result["data_quality_score"] < 70:
            validation_result["is_structured"] = False
        
        return validation_result

    @staticmethod
    def _detect_header_rows(df: pd.DataFrame) -> List[int]:
        """Detect potential header rows within the data."""
        header_rows = []
        
        for idx, row in df.iterrows():
            # Check if row contains mostly text and looks like headers
            text_ratio = sum(1 for val in row if isinstance(val, str) and val.strip()) / len(row)
            if text_ratio > 0.7 and idx > 0:  # Skip first row as it's already the header
                header_rows.append(idx)
        
        return header_rows

    @staticmethod
    def _detect_garbage_values(df: pd.DataFrame) -> List[str]:
        """Detect columns with garbage values."""
        garbage_columns = []
        
        for col in df.columns:
            if df[col].dtype == 'object':
                sample_values = df[col].dropna().astype(str).head(20)
                
                # Check for common garbage patterns
                garbage_patterns = [
                    r'^[^\w\s]+$',  # Only special characters
                    r'^[0-9\s\-\.]+$',  # Only numbers and basic punctuation
                    r'^[a-zA-Z]{1,2}$',  # Very short strings (likely codes)
                    r'^[^a-zA-Z0-9\s]{3,}$',  # Long strings of special characters
                ]
                
                garbage_count = 0
                for val in sample_values:
                    for pattern in garbage_patterns:
                        if re.match(pattern, str(val)):
                            garbage_count += 1
                            break
                
                # If more than 50% of values look like garbage
                if len(sample_values) > 0 and garbage_count / len(sample_values) > 0.5:
                    garbage_columns.append(col)
        
        return garbage_columns

    @staticmethod
    def correct_schema(df: pd.DataFrame, validation_result: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Correct schema issues in the DataFrame.
        
        Args:
            df: pandas DataFrame to correct
            validation_result: Validation results from validate_data_structure
            
        Returns:
            Tuple of (corrected DataFrame, correction report)
        """
        df_corrected = df.copy()
        correction_report = {
            "corrections_applied": [],
            "rows_removed": 0,
            "columns_modified": [],
            "data_types_converted": []
        }
        
        # Handle missing headers
        if "missing_headers" in validation_result["schema_issues"]:
            df_corrected = ValidationService._add_column_headers(df_corrected)
            correction_report["corrections_applied"].append("Added column headers")
        
        # Handle header rows in data
        if "header_in_data" in validation_result["schema_issues"]:
            header_rows = ValidationService._detect_header_rows(df_corrected)
            if header_rows:
                df_corrected = df_corrected.drop(header_rows)
                correction_report["rows_removed"] += len(header_rows)
                correction_report["corrections_applied"].append(f"Removed {len(header_rows)} header rows from data")
        
        # Handle duplicate columns
        if "duplicate_columns" in validation_result["schema_issues"]:
            df_corrected = ValidationService._fix_duplicate_columns(df_corrected)
            correction_report["corrections_applied"].append("Fixed duplicate column names")
        
        # Handle mixed data types
        if "mixed_types" in validation_result["schema_issues"]:
            df_corrected, type_conversions = ValidationService._fix_mixed_data_types(df_corrected)
            correction_report["data_types_converted"] = type_conversions
            correction_report["corrections_applied"].append("Fixed mixed data types")
        
        # Handle garbage values
        if "garbage_values" in validation_result["schema_issues"]:
            df_corrected, garbage_fixes = ValidationService._clean_garbage_values(df_corrected)
            correction_report["corrections_applied"].append("Cleaned garbage values")
            correction_report["columns_modified"].extend(garbage_fixes)
        
        # Handle high missing values
        if "high_missing" in validation_result["schema_issues"]:
            df_corrected = ValidationService._handle_high_missing_columns(df_corrected)
            correction_report["corrections_applied"].append("Handled high missing value columns")
        
        # Remove completely empty rows
        empty_rows_before = len(df_corrected)
        df_corrected = df_corrected.dropna(how='all')
        empty_rows_removed = empty_rows_before - len(df_corrected)
        if empty_rows_removed > 0:
            correction_report["rows_removed"] += empty_rows_removed
            correction_report["corrections_applied"].append(f"Removed {empty_rows_removed} empty rows")
        
        return df_corrected, correction_report

    @staticmethod
    def _add_column_headers(df: pd.DataFrame) -> pd.DataFrame:
        """Add meaningful column headers to DataFrame."""
        # Generate column names based on data content
        new_columns = []
        for i, col in enumerate(df.columns):
            if isinstance(col, int):
                # Try to infer column name from first few non-null values
                sample_values = df[col].dropna().head(5).astype(str)
                if len(sample_values) > 0:
                    # Use the most common value as column name
                    most_common = sample_values.mode().iloc[0] if not sample_values.mode().empty else f"column_{i+1}"
                    new_columns.append(most_common)
                else:
                    new_columns.append(f"column_{i+1}")
            else:
                new_columns.append(str(col))
        
        df.columns = new_columns
        return df

    @staticmethod
    def _fix_duplicate_columns(df: pd.DataFrame) -> pd.DataFrame:
        """Fix duplicate column names by adding suffixes."""
        new_columns = []
        column_counts = {}
        
        for col in df.columns:
            if col in column_counts:
                column_counts[col] += 1
                new_columns.append(f"{col}_{column_counts[col]}")
            else:
                column_counts[col] = 0
                new_columns.append(col)
        
        df.columns = new_columns
        return df

    @staticmethod
    def _fix_mixed_data_types(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """Fix mixed data types in columns."""
        type_conversions = []
        
        for col in df.columns:
            if df[col].dtype == 'object':
                # Try to convert to numeric first
                numeric_series = pd.to_numeric(df[col], errors='coerce')
                if not numeric_series.isna().all():
                    # If most values can be converted to numeric, do it
                    non_null_ratio = numeric_series.notna().sum() / len(df[col])
                    if non_null_ratio > 0.7:
                        df[col] = numeric_series
                        type_conversions.append(f"{col}: object -> numeric")
                        continue
                
                # Try to convert to datetime
                try:
                    datetime_series = pd.to_datetime(df[col], errors='coerce')
                    if not datetime_series.isna().all():
                        non_null_ratio = datetime_series.notna().sum() / len(df[col])
                        if non_null_ratio > 0.7:
                            df[col] = datetime_series
                            type_conversions.append(f"{col}: object -> datetime")
                            continue
                except:
                    pass
                
                # Keep as string but clean it
                df[col] = df[col].astype(str).str.strip()
                type_conversions.append(f"{col}: cleaned strings")
        
        return df, type_conversions

    @staticmethod
    def _clean_garbage_values(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """Clean garbage values from DataFrame."""
        cleaned_columns = []
        
        for col in df.columns:
            if df[col].dtype == 'object':
                original_nulls = df[col].isna().sum()
                
                # Clean string values
                df[col] = df[col].astype(str).str.strip()
                
                # Replace obvious garbage with NaN
                garbage_patterns = [
                    r'^[^\w\s]+$',  # Only special characters
                    r'^[^a-zA-Z0-9\s]{3,}$',  # Long strings of special characters
                ]
                
                for pattern in garbage_patterns:
                    mask = df[col].str.match(pattern, na=False)
                    df.loc[mask, col] = np.nan
                
                # Convert empty strings to NaN
                df[col] = df[col].replace('', np.nan)
                df[col] = df[col].replace('nan', np.nan)
                df[col] = df[col].replace('NaN', np.nan)
                df[col] = df[col].replace('null', np.nan)
                df[col] = df[col].replace('NULL', np.nan)
                
                new_nulls = df[col].isna().sum()
                if new_nulls > original_nulls:
                    cleaned_columns.append(col)
        
        return df, cleaned_columns

    @staticmethod
    def _handle_high_missing_columns(df: pd.DataFrame) -> pd.DataFrame:
        """Handle columns with high missing values."""
        missing_threshold = 0.8
        
        for col in df.columns:
            missing_ratio = df[col].isna().sum() / len(df)
            if missing_ratio > missing_threshold:
                # Fill with appropriate default values
                if df[col].dtype in ['int64', 'float64']:
                    df[col] = df[col].fillna(0)
                else:
                    df[col] = df[col].fillna('Unknown')
        
        return df

    @staticmethod
    def generate_ai_schema_correction(df: pd.DataFrame, validation_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate AI-powered schema correction recommendations.
        
        Args:
            df: pandas DataFrame
            validation_result: Validation results
            
        Returns:
            Dictionary with AI recommendations
        """
        ai_recommendations = {
            "schema_analysis": {},
            "recommended_actions": [],
            "confidence_score": 0.0
        }
        
        # Analyze column patterns
        column_analysis = {}
        for col in df.columns:
            col_info = {
                "dtype": str(df[col].dtype),
                "missing_ratio": df[col].isna().sum() / len(df),
                "unique_ratio": df[col].nunique() / len(df),
                "sample_values": df[col].dropna().head(3).tolist()
            }
            
            # Detect potential data types
            if df[col].dtype == 'object':
                sample_str = ' '.join([str(v) for v in col_info["sample_values"]])
                
                # Check for date patterns
                date_patterns = [r'\d{4}-\d{2}-\d{2}', r'\d{2}/\d{2}/\d{4}', r'\d{1,2}/\d{1,2}/\d{2,4}']
                if any(re.search(pattern, sample_str) for pattern in date_patterns):
                    col_info["suggested_type"] = "datetime"
                    ai_recommendations["recommended_actions"].append(f"Convert '{col}' to datetime format")
                
                # Check for numeric patterns
                elif re.search(r'^\d+\.?\d*$', sample_str):
                    col_info["suggested_type"] = "numeric"
                    ai_recommendations["recommended_actions"].append(f"Convert '{col}' to numeric format")
                
                # Check for categorical patterns
                elif col_info["unique_ratio"] < 0.1:
                    col_info["suggested_type"] = "categorical"
                    ai_recommendations["recommended_actions"].append(f"Treat '{col}' as categorical variable")
            
            column_analysis[col] = col_info
        
        ai_recommendations["schema_analysis"] = column_analysis
        
        # Calculate confidence score based on data quality
        confidence_factors = []
        
        # Factor 1: Data completeness
        avg_completeness = 1 - np.mean([col_info["missing_ratio"] for col_info in column_analysis.values()])
        confidence_factors.append(avg_completeness * 0.3)
        
        # Factor 2: Data consistency
        consistent_types = sum(1 for col_info in column_analysis.values() 
                             if col_info["dtype"] != 'object' or "suggested_type" in col_info)
        type_consistency = consistent_types / len(column_analysis)
        confidence_factors.append(type_consistency * 0.4)
        
        # Factor 3: Schema clarity
        clear_schema = 1 - len(validation_result["schema_issues"]) * 0.1
        confidence_factors.append(max(0, clear_schema) * 0.3)
        
        ai_recommendations["confidence_score"] = sum(confidence_factors)
        
        return ai_recommendations
