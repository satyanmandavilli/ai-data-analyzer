import React from 'react';
import {
  Box,
  Typography,
  Paper,
  Grid,
  Card,
  CardContent,
  Chip,
  Divider,
  Alert
} from '@mui/material';
import {
  CheckCircle,
  Warning,
  Info,
  TrendingUp
} from '@mui/icons-material';

const ResultsDisplay = ({ results }) => {
  if (!results) return null;

  const { analysis_results, cleaned_rows, cleaned_cols, original_rows, original_cols } = results;

  return (
    <Box sx={{ width: '100%', mt: 4 }}>
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        📋 Analysis Results
      </Typography>

      {/* Summary Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ backgroundColor: 'primary.main', color: 'white' }}>
            <CardContent>
              <Typography variant="h6">Original Data</Typography>
              <Typography variant="h3">{original_rows?.toLocaleString()}</Typography>
              <Typography variant="body2">
                rows × {original_cols} columns
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ backgroundColor: 'success.main', color: 'white' }}>
            <CardContent>
              <Typography variant="h6">Cleaned Data</Typography>
              <Typography variant="h3">{cleaned_rows?.toLocaleString()}</Typography>
              <Typography variant="body2">
                rows × {cleaned_cols} columns
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ backgroundColor: 'warning.main', color: 'white' }}>
            <CardContent>
              <Typography variant="h6">Duplicates Removed</Typography>
              <Typography variant="h3">
                {analysis_results?.cleaning_report?.duplicates_removed || 0}
              </Typography>
              <Typography variant="body2">duplicate rows</Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ backgroundColor: 'info.main', color: 'white' }}>
            <CardContent>
              <Typography variant="h6">Missing Values</Typography>
              <Typography variant="h3">
                {analysis_results?.cleaning_report?.missing_values_filled || 0}
              </Typography>
              <Typography variant="body2">values filled</Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* AI Insights */}
      {analysis_results?.insights && (
        <Paper sx={{ p: 3, mb: 3 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
            <TrendingUp sx={{ mr: 1, color: 'primary.main' }} />
            <Typography variant="h5">
              AI Insights
            </Typography>
            <Chip 
              label={analysis_results.insights.source === 'ai' ? 'AI-Powered' : 'Rule-Based'} 
              size="small" 
              color="primary" 
              sx={{ ml: 2 }}
            />
          </Box>
          <Typography variant="body1" paragraph>
            {analysis_results.insights.summary}
          </Typography>
        </Paper>
      )}

      {/* Data Profile */}
      {analysis_results?.data_profile && (
        <Paper sx={{ p: 3, mb: 3 }}>
          <Typography variant="h5" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
            <Info sx={{ mr: 1, color: 'info.main' }} />
            Data Profile
          </Typography>
          <Divider sx={{ my: 2 }} />
          
          <Typography variant="body1" paragraph>
            <strong>Total Columns:</strong> {analysis_results.data_profile.shape.columns}
          </Typography>

          <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>
            Column Details (First 10)
          </Typography>
          <Grid container spacing={2}>
            {analysis_results.data_profile.columns.slice(0, 10).map((col, idx) => (
              <Grid item xs={12} sm={6} md={4} key={idx}>
                <Card variant="outlined">
                  <CardContent>
                    <Typography variant="subtitle1" gutterBottom>
                      <strong>{col.name}</strong>
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Type: {col.dtype}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Unique: {col.unique}
                    </Typography>
                    {col.missing > 0 && (
                      <Chip
                        label={`${col.missing} missing`}
                        size="small"
                        color="warning"
                        sx={{ mt: 1 }}
                      />
                    )}
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Paper>
      )}

      {/* Outliers Summary */}
      {analysis_results?.outliers && Object.keys(analysis_results.outliers).length > 0 && (
        <Paper sx={{ p: 3, mb: 3 }}>
          <Typography variant="h5" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
            <Warning sx={{ mr: 1, color: 'warning.main' }} />
            Outliers Detected
          </Typography>
          <Divider sx={{ my: 2 }} />
          
          <Grid container spacing={2}>
            {Object.entries(analysis_results.outliers).slice(0, 6).map(([col, info], idx) => (
              <Grid item xs={12} sm={6} md={4} key={idx}>
                <Alert severity="warning" sx={{ height: '100%' }}>
                  <Typography variant="subtitle2">
                    <strong>{col}</strong>
                  </Typography>
                  <Typography variant="body2">
                    {info.count} outliers ({info.percentage.toFixed(1)}%)
                  </Typography>
                </Alert>
              </Grid>
            ))}
          </Grid>
        </Paper>
      )}

      {/* Cleaning Success */}
      <Paper sx={{ p: 3, backgroundColor: 'success.light' }}>
        <Box sx={{ display: 'flex', alignItems: 'center' }}>
          <CheckCircle sx={{ mr: 2, fontSize: 40, color: 'success.dark' }} />
          <Box>
            <Typography variant="h6" color="success.dark">
              Data Cleaning Completed Successfully
            </Typography>
            <Typography variant="body2" color="success.dark">
              Your dataset has been analyzed and cleaned. Scroll down to view detailed visualizations.
            </Typography>
          </Box>
        </Box>
      </Paper>
    </Box>
  );
};

export default ResultsDisplay;


