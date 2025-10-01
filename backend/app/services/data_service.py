import pandas as pd
import numpy as np
from io import BytesIO
import json


class DataService:
    """Service for data processing and cleaning operations."""

    @staticmethod
    def load_file(file_content: bytes, filename: str) -> pd.DataFrame:
        """
        Load data from file content.
        
        Args:
            file_content: File content as bytes
            filename: Name of the file
            
        Returns:
            pandas DataFrame
        """
        try:
            if filename.endswith('.csv'):
                # Try different encodings and separators for CSV files
                try:
                    df = pd.read_csv(BytesIO(file_content), encoding='utf-8')
                except UnicodeDecodeError:
                    try:
                        df = pd.read_csv(BytesIO(file_content), encoding='latin-1')
                    except UnicodeDecodeError:
                        df = pd.read_csv(BytesIO(file_content), encoding='cp1252')
            elif filename.endswith('.tsv'):
                # Tab-separated values
                try:
                    df = pd.read_csv(BytesIO(file_content), sep='\t', encoding='utf-8')
                except UnicodeDecodeError:
                    try:
                        df = pd.read_csv(BytesIO(file_content), sep='\t', encoding='latin-1')
                    except UnicodeDecodeError:
                        df = pd.read_csv(BytesIO(file_content), sep='\t', encoding='cp1252')
            elif filename.endswith('.txt'):
                # Try to detect delimiter for text files
                try:
                    df = pd.read_csv(BytesIO(file_content), sep=None, engine='python', encoding='utf-8')
                except UnicodeDecodeError:
                    try:
                        df = pd.read_csv(BytesIO(file_content), sep=None, engine='python', encoding='latin-1')
                    except UnicodeDecodeError:
                        df = pd.read_csv(BytesIO(file_content), sep=None, engine='python', encoding='cp1252')
            elif filename.endswith('.json'):
                # JSON files
                try:
                    df = pd.read_json(BytesIO(file_content))
                except ValueError:
                    # Try reading as JSON lines
                    df = pd.read_json(BytesIO(file_content), lines=True)
            elif filename.endswith('.parquet'):
                # Parquet files
                df = pd.read_parquet(BytesIO(file_content))
            elif filename.endswith(('.xlsx', '.xls')):
                # For Excel files, try to read the first sheet
                df = pd.read_excel(BytesIO(file_content), sheet_name=0)
            else:
                raise ValueError(f"Unsupported file format: {filename}")
            
            # Clean column names - remove extra whitespace and replace problematic characters
            df.columns = df.columns.str.strip().str.replace(' ', '_').str.replace('(', '').str.replace(')', '')
            
            # Ensure we have a valid DataFrame
            if df.empty:
                raise ValueError("The file appears to be empty or contains no valid data")
            
            return df
        except Exception as e:
            raise Exception(f"Error loading file: {str(e)}")

    @staticmethod
    def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
        """
        Clean the dataset by removing duplicates, handling missing values, etc.
        
        Args:
            df: pandas DataFrame to clean
            
        Returns:
            Tuple of (cleaned DataFrame, cleaning report dict)
        """
        original_shape = df.shape
        report = {
            "original_rows": original_shape[0],
            "original_cols": original_shape[1],
            "duplicates_removed": 0,
            "missing_values_filled": 0,
            "columns_dropped": []
        }
        
        # Remove duplicates
        duplicates_count = df.duplicated().sum()
        df = df.drop_duplicates()
        report["duplicates_removed"] = int(duplicates_count)
        
        # Handle missing values and garbage values
        for col in df.columns:
            # First, clean any remaining garbage values
            if df[col].dtype == 'object':
                # Replace common garbage values with NaN
                garbage_values = ['', 'nan', 'NaN', 'null', 'NULL', 'None', 'N/A', 'n/a', '#N/A', '#VALUE!', '#REF!']
                df[col] = df[col].replace(garbage_values, np.nan)
                
                # Clean whitespace and convert to proper types where possible
                df[col] = df[col].astype(str).str.strip()
                df[col] = df[col].replace('', np.nan)
            
            missing_count = df[col].isna().sum()
            if missing_count > 0:
                report["missing_values_filled"] += int(missing_count)
                
                # Fill based on data type
                if df[col].dtype in ['int64', 'float64']:
                    # Fill numeric with median, but handle case where all values are NaN
                    if not df[col].isna().all():
                        median_val = df[col].median()
                        if not pd.isna(median_val):
                            df[col].fillna(median_val, inplace=True)
                        else:
                            # If median is NaN, fill with 0
                            df[col].fillna(0, inplace=True)
                    else:
                        # If all values are NaN, fill with 0
                        df[col].fillna(0, inplace=True)
                else:
                    # Fill categorical with mode or 'Unknown'
                    mode_value = df[col].mode()
                    if len(mode_value) > 0:
                        df[col].fillna(mode_value[0], inplace=True)
                    else:
                        df[col].fillna('Unknown', inplace=True)
        
        # Drop columns with all missing values
        cols_before = df.shape[1]
        df = df.dropna(axis=1, how='all')
        cols_after = df.shape[1]
        
        if cols_before > cols_after:
            report["columns_dropped"] = list(set(df.columns) - set(df.columns))
        
        report["cleaned_rows"] = df.shape[0]
        report["cleaned_cols"] = df.shape[1]
        
        return df, report

    @staticmethod
    def generate_data_profile(df: pd.DataFrame) -> dict:
        """
        Generate a comprehensive data profile.
        
        Args:
            df: pandas DataFrame to profile
            
        Returns:
            Dictionary with profiling information
        """
        profile = {
            "shape": {"rows": df.shape[0], "columns": df.shape[1]},
            "columns": [],
            "numeric_summary": {},
            "missing_values": {},
            "data_types": {}
        }
        
        for col in df.columns:
            col_info = {
                "name": col,
                "dtype": str(df[col].dtype),
                "missing": int(df[col].isna().sum()),
                "unique": int(df[col].nunique())
            }
            
            if df[col].dtype in ['int64', 'float64']:
                # Calculate stats safely, handling NaN values
                col_stats = {}
                
                # Min and max
                col_min = df[col].min()
                col_max = df[col].max()
                col_stats["min"] = float(col_min) if not pd.isna(col_min) else None
                col_stats["max"] = float(col_max) if not pd.isna(col_max) else None
                
                # Mean, median, std - only calculate if we have valid numeric data
                if not df[col].isna().all():
                    col_mean = df[col].mean()
                    col_median = df[col].median()
                    col_std = df[col].std()
                    
                    col_stats["mean"] = float(col_mean) if not pd.isna(col_mean) else None
                    col_stats["median"] = float(col_median) if not pd.isna(col_median) else None
                    col_stats["std"] = float(col_std) if not pd.isna(col_std) else None
                else:
                    col_stats["mean"] = None
                    col_stats["median"] = None
                    col_stats["std"] = None
                
                col_info["stats"] = col_stats
            
            profile["columns"].append(col_info)
        
        return profile

    @staticmethod
    def detect_outliers(df: pd.DataFrame) -> dict:
        """
        Detect outliers in numeric columns using IQR method.
        
        Args:
            df: pandas DataFrame
            
        Returns:
            Dictionary with outlier information per column
        """
        outliers = {}
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            # Skip columns that are all NaN
            if df[col].isna().all():
                continue
                
            # Calculate quantiles, handling NaN values
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            
            # Skip if quantiles are NaN (no variance in data)
            if pd.isna(Q1) or pd.isna(Q3):
                continue
                
            IQR = Q3 - Q1
            
            # Skip if IQR is 0 (no variance)
            if IQR == 0:
                continue
            
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outlier_mask = (df[col] < lower_bound) | (df[col] > upper_bound)
            outlier_count = outlier_mask.sum()
            
            if outlier_count > 0:
                outliers[col] = {
                    "count": int(outlier_count),
                    "percentage": float(outlier_count / len(df) * 100),
                    "lower_bound": float(lower_bound),
                    "upper_bound": float(upper_bound)
                }
        
        return outliers

    @staticmethod
    def calculate_correlation(df: pd.DataFrame) -> dict:
        """
        Calculate correlation matrix for numeric columns.
        
        Args:
            df: pandas DataFrame
            
        Returns:
            Dictionary with correlation data
        """
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.shape[1] < 2:
            return {"message": "Not enough numeric columns for correlation"}
        
        corr_matrix = numeric_df.corr()
        
        # Replace NaN values with 0 in correlation matrix
        corr_matrix = corr_matrix.fillna(0)
        
        # Convert to format suitable for frontend, ensuring no NaN values
        correlation_data = {
            "columns": list(corr_matrix.columns),
            "matrix": DataService._safe_convert_to_list(corr_matrix.values)
        }
        
        # Find strong correlations
        strong_correlations = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                corr_value = corr_matrix.iloc[i, j]
                # Check for valid correlation values (not NaN)
                if not pd.isna(corr_value) and abs(corr_value) > 0.7:
                    strong_correlations.append({
                        "col1": corr_matrix.columns[i],
                        "col2": corr_matrix.columns[j],
                        "correlation": float(corr_value)
                    })
        
        correlation_data["strong_correlations"] = strong_correlations
        
        return correlation_data

    @staticmethod
    def _safe_convert_to_list(data) -> list:
        """
        Safely convert numpy array or pandas data to list, replacing NaN values.
        
        Args:
            data: numpy array or pandas data structure
            
        Returns:
            List with NaN values replaced by None
        """
        if hasattr(data, 'tolist'):
            # For numpy arrays
            result = data.tolist()
        else:
            result = data
        
        # Recursively replace NaN values
        if isinstance(result, list):
            return [DataService._safe_convert_to_list(item) if isinstance(item, (list, dict)) 
                   else (None if DataService._is_nan_like(item) else item) for item in result]
        elif isinstance(result, dict):
            return {key: (None if DataService._is_nan_like(value) else value) if not isinstance(value, (list, dict))
                   else DataService._safe_convert_to_list(value) for key, value in result.items()}
        else:
            return None if DataService._is_nan_like(result) else result

    @staticmethod
    def _deep_clean_for_json(data):
        """
        Deep clean data structure to ensure JSON serialization compatibility.
        This is a more aggressive cleaning function for problematic data.
        """
        import json
        
        def clean_value(value):
            """Clean a single value for JSON serialization."""
            if DataService._is_nan_like(value):
                return None
            elif isinstance(value, (np.integer, np.floating)):
                if np.isnan(value) or np.isinf(value):
                    return None
                return value.item()
            elif isinstance(value, np.ndarray):
                return [clean_value(v) for v in value.tolist()]
            elif isinstance(value, pd.Series):
                return [clean_value(v) for v in value.tolist()]
            elif isinstance(value, pd.DataFrame):
                return value.to_dict(orient='records')
            elif isinstance(value, (list, tuple)):
                return [clean_value(v) for v in value]
            elif isinstance(value, dict):
                return {k: clean_value(v) for k, v in value.items()}
            else:
                return value
        
        try:
            cleaned = clean_value(data)
            # Test JSON serialization
            json.dumps(cleaned)
            return cleaned
        except (TypeError, ValueError) as e:
            # If still fails, return a safe fallback
            print(f"Warning: JSON serialization failed even after cleaning: {e}")
            return {"error": "Data could not be serialized", "original_type": str(type(data))}

    @staticmethod
    def _is_nan_like(value) -> bool:
        """
        Check if a value is NaN-like (including various NaN representations).
        
        Args:
            value: Value to check
            
        Returns:
            True if value is NaN-like, False otherwise
        """
        try:
            # Check for pandas NaN
            if pd.isna(value):
                return True
            
            # Check for numpy NaN
            if hasattr(value, 'dtype') and 'float' in str(value.dtype):
                if np.isnan(value):
                    return True
            
            # Check for string representations of NaN
            if isinstance(value, str):
                if value.lower() in ['nan', 'null', 'none', 'n/a', '#n/a', '#value!', '#ref!', 'inf', '-inf']:
                    return True
            
            # Check for float NaN and infinity
            if isinstance(value, float):
                if str(value).lower() in ['nan', 'inf', '-inf']:
                    return True
                if np.isnan(value) or np.isinf(value):
                    return True
            
            # Check for numpy scalar NaN
            if hasattr(value, 'item'):
                try:
                    scalar_val = value.item()
                    if isinstance(scalar_val, float) and (np.isnan(scalar_val) or np.isinf(scalar_val)):
                        return True
                except (ValueError, TypeError):
                    pass
                
            return False
        except (TypeError, ValueError):
            return False

    @staticmethod
    def dataframe_to_json(df: pd.DataFrame, max_rows: int = 1000) -> list:
        """
        Convert DataFrame to JSON-serializable format.
        
        Args:
            df: pandas DataFrame
            max_rows: Maximum number of rows to include
            
        Returns:
            List of dictionaries
        """
        # Limit rows for performance
        df_subset = df.head(max_rows)
        
        # More comprehensive NaN handling for JSON serialization
        # Replace all types of NaN values with None
        df_subset = df_subset.replace({np.nan: None})
        df_subset = df_subset.replace({float('nan'): None})
        df_subset = df_subset.replace({pd.NaType(): None})
        
        # Handle any remaining NaN values that might be in the data
        df_subset = df_subset.where(pd.notnull(df_subset), None)
        
        # Convert to dict first, then recursively clean any remaining NaN values
        result = df_subset.to_dict(orient='records')
        
        # Apply additional cleaning to ensure no NaN values remain
        return DataService._safe_convert_to_list(result)


