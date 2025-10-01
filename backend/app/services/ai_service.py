import os
import json
import boto3
from typing import Optional


class AIService:
    """Service for AI-powered analysis using AWS Bedrock."""
    
    def __init__(self):
        self.aws_region = os.getenv("AWS_REGION", "us-east-1")
        self.model_id = os.getenv("CLAUDE_MODEL_ID", "anthropic.claude-3-5-sonnet-20241022-v2:0")
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize AWS Bedrock client if credentials are available."""
        try:
            aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
            aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
            
            # Check if we have valid credentials (not placeholder)
            if (aws_access_key and aws_secret_key and 
                aws_access_key != "your_access_key_here" and
                aws_secret_key != "your_secret_key_here"):
                
                self.client = boto3.client(
                    service_name='bedrock-runtime',
                    region_name=self.aws_region,
                    aws_access_key_id=aws_access_key,
                    aws_secret_access_key=aws_secret_key
                )
            else:
                print("AWS credentials not configured. AI features will use fallback mode.")
        except Exception as e:
            print(f"Failed to initialize AWS Bedrock client: {str(e)}")
            self.client = None
    
    def generate_insights(self, data_profile: dict, cleaning_report: dict) -> dict:
        """
        Generate AI-powered insights about the dataset.
        
        Args:
            data_profile: Data profiling information
            cleaning_report: Data cleaning report
            
        Returns:
            Dictionary with insights
        """
        if not self.client:
            return self._generate_fallback_insights(data_profile, cleaning_report)
        
        try:
            prompt = self._create_insights_prompt(data_profile, cleaning_report)
            
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 1024,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                })
            )
            
            result = json.loads(response['body'].read())
            insights_text = result['content'][0]['text']
            
            return {
                "summary": insights_text,
                "source": "ai"
            }
            
        except Exception as e:
            print(f"AI insights generation failed: {str(e)}")
            return self._generate_fallback_insights(data_profile, cleaning_report)
    
    def _create_insights_prompt(self, data_profile: dict, cleaning_report: dict) -> str:
        """Create a prompt for AI insights generation."""
        return f"""Analyze the following dataset and provide key insights:

Dataset Profile:
- Rows: {data_profile['shape']['rows']}
- Columns: {data_profile['shape']['columns']}

Cleaning Report:
- Duplicates removed: {cleaning_report.get('duplicates_removed', 0)}
- Missing values filled: {cleaning_report.get('missing_values_filled', 0)}

Column Details:
{json.dumps(data_profile['columns'][:10], indent=2)}

Provide a concise analysis covering:
1. Data quality assessment
2. Notable patterns or characteristics
3. Recommendations for further analysis
4. Potential data issues or concerns

Keep your response under 200 words."""
    
    def _generate_fallback_insights(self, data_profile: dict, cleaning_report: dict) -> dict:
        """Generate comprehensive insights without AI when AWS is not available."""
        shape = data_profile['shape']
        
        insights = []
        recommendations = []
        
        # Basic dataset info
        insights.append(f"Dataset contains {shape['rows']:,} rows and {shape['columns']} columns.")
        
        # Cleaning summary
        if cleaning_report.get('duplicates_removed', 0) > 0:
            insights.append(f"Removed {cleaning_report['duplicates_removed']} duplicate rows.")
            recommendations.append("Consider investigating why duplicates occurred in your data collection process.")
        
        if cleaning_report.get('missing_values_filled', 0) > 0:
            insights.append(f"Handled {cleaning_report['missing_values_filled']} missing values.")
            recommendations.append("Review the data collection process to minimize missing values in the future.")
        
        # Column analysis
        numeric_cols = [col for col in data_profile['columns'] if col['dtype'] in ['int64', 'float64']]
        categorical_cols = [col for col in data_profile['columns'] if col['dtype'] == 'object']
        
        insights.append(f"Found {len(numeric_cols)} numeric and {len(categorical_cols)} categorical columns.")
        
        # Data quality assessment
        total_missing = sum(col['missing'] for col in data_profile['columns'])
        if total_missing == 0:
            insights.append("No missing values detected - excellent data quality!")
        else:
            missing_percentage = (total_missing / (shape['rows'] * shape['columns'])) * 100
            if missing_percentage < 5:
                insights.append("Very low missing data rate - good data quality.")
            elif missing_percentage < 15:
                insights.append("Moderate missing data rate - acceptable for most analyses.")
            else:
                insights.append("High missing data rate - consider data collection improvements.")
                recommendations.append("High missing data rate detected. Consider imputation strategies or data collection improvements.")
        
        # High cardinality analysis
        high_cardinality = [col['name'] for col in data_profile['columns'] 
                          if col['unique'] > shape['rows'] * 0.9]
        if high_cardinality:
            insights.append(f"Columns with high cardinality: {', '.join(high_cardinality[:3])}")
            recommendations.append("High cardinality columns may be identifiers or require special handling in analysis.")
        
        # Numeric column insights
        if numeric_cols:
            # Find columns with high variance
            high_variance_cols = []
            for col in numeric_cols:
                if 'stats' in col and col['stats'].get('std', 0) > 0:
                    cv = col['stats']['std'] / col['stats']['mean'] if col['stats']['mean'] != 0 else 0
                    if cv > 1.0:  # Coefficient of variation > 1
                        high_variance_cols.append(col['name'])
            
            if high_variance_cols:
                insights.append(f"High variance detected in: {', '.join(high_variance_cols[:3])}")
                recommendations.append("High variance columns may contain outliers or represent different populations.")
        
        # Data size recommendations
        if shape['rows'] < 100:
            recommendations.append("Small dataset - consider collecting more data for robust statistical analysis.")
        elif shape['rows'] > 100000:
            insights.append("Large dataset - consider sampling for exploratory analysis.")
        
        # Column count recommendations
        if shape['columns'] > 50:
            recommendations.append("High-dimensional data - consider dimensionality reduction techniques.")
        
        return {
            "summary": " ".join(insights),
            "recommendations": recommendations,
            "source": "rule-based"
        }


