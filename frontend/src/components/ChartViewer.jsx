import React from 'react';
import { Box, Typography, Paper, Grid } from '@mui/material';
import {
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', '#82CA9D', '#FFC658'];

const ChartViewer = ({ charts }) => {
  if (!charts || Object.keys(charts).length === 0) {
    return null;
  }

  const renderBarChart = (chart) => {
    if (!chart.data || chart.data.length === 0) {
      return (
        <Typography variant="body2" color="text.secondary" align="center" sx={{ py: 4 }}>
          {chart.message || 'No data available'}
        </Typography>
      );
    }

    return (
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={chart.data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey={chart.data[0].category ? 'category' : chart.data[0].column ? 'column' : 'name'} />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey={chart.data[0].value !== undefined ? 'value' : 'count'} fill="#8884d8" />
        </BarChart>
      </ResponsiveContainer>
    );
  };

  const renderPieChart = (chart) => {
    return (
      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            data={chart.data}
            cx="50%"
            cy="50%"
            labelLine={false}
            label={(entry) => `${entry.name}: ${entry.value}`}
            outerRadius={80}
            fill="#8884d8"
            dataKey="value"
          >
            {chart.data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip />
        </PieChart>
      </ResponsiveContainer>
    );
  };

  const renderHistogram = (distribution) => {
    return (
      <Box key={distribution.column} sx={{ mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          {distribution.title}
        </Typography>
        <ResponsiveContainer width="100%" height={250}>
          <BarChart data={distribution.data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="bin" angle={-45} textAnchor="end" height={80} />
            <YAxis />
            <Tooltip />
            <Bar dataKey="count" fill="#82ca9d" />
          </BarChart>
        </ResponsiveContainer>
        {distribution.stats && (
          <Box sx={{ mt: 1, p: 1, backgroundColor: 'action.hover', borderRadius: 1 }}>
            <Typography variant="caption" display="block">
              Mean: {distribution.stats.mean?.toFixed(2)} | 
              Median: {distribution.stats.median?.toFixed(2)} | 
              Std: {distribution.stats.std?.toFixed(2)}
            </Typography>
          </Box>
        )}
      </Box>
    );
  };

  return (
    <Box sx={{ width: '100%', mt: 4 }}>
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        📊 Visualizations
      </Typography>

      <Grid container spacing={3}>
        {/* Data Quality Chart */}
        {charts.data_quality && (
          <Grid item xs={12} md={6}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                {charts.data_quality.title}
              </Typography>
              {renderBarChart(charts.data_quality)}
            </Paper>
          </Grid>
        )}

        {/* Column Types Chart */}
        {charts.column_types && (
          <Grid item xs={12} md={6}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                {charts.column_types.title}
              </Typography>
              {renderPieChart(charts.column_types)}
            </Paper>
          </Grid>
        )}

        {/* Missing Values Chart */}
        {charts.missing_values && (
          <Grid item xs={12}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                {charts.missing_values.title}
              </Typography>
              {renderBarChart(charts.missing_values)}
            </Paper>
          </Grid>
        )}

        {/* Outliers Chart */}
        {charts.outliers && (
          <Grid item xs={12}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                {charts.outliers.title}
              </Typography>
              {renderBarChart(charts.outliers)}
            </Paper>
          </Grid>
        )}

        {/* Distribution Charts */}
        {charts.distributions && charts.distributions.length > 0 && (
          <Grid item xs={12}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
                Numeric Distributions
              </Typography>
              {charts.distributions.map(renderHistogram)}
            </Paper>
          </Grid>
        )}

        {/* Correlation Matrix */}
        {charts.correlation && charts.correlation.strong_correlations && (
          <Grid item xs={12}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Strong Correlations
              </Typography>
              {charts.correlation.strong_correlations.length > 0 ? (
                <Box>
                  {charts.correlation.strong_correlations.map((corr, idx) => (
                    <Typography key={idx} variant="body2" sx={{ mb: 1 }}>
                      <strong>{corr.col1}</strong> ↔ <strong>{corr.col2}</strong>: {corr.correlation.toFixed(3)}
                    </Typography>
                  ))}
                </Box>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  No strong correlations found
                </Typography>
              )}
            </Paper>
          </Grid>
        )}
      </Grid>
    </Box>
  );
};

export default ChartViewer;


