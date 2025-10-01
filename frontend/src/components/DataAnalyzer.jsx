import React, { useState } from 'react';
import { Box, Container, CircularProgress, Typography, Paper } from '@mui/material';
import { Toaster, toast } from 'react-hot-toast';
import FileUpload from './FileUpload';
import ResultsDisplay from './ResultsDisplay';
import ChartViewer from './ChartViewer';
import { analyzeFile } from '../services/api';

const DataAnalyzer = () => {
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const handleFileSelect = async (file) => {
    setUploading(true);
    setUploadProgress(0);
    setError(null);
    setResults(null);

    try {
      toast.loading('Analyzing your data...', { id: 'upload' });

      const response = await analyzeFile(file, (progress) => {
        setUploadProgress(progress);
      });

      // Simulate processing time for better UX
      setUploadProgress(100);
      
      setTimeout(() => {
        setResults(response.results);
        setUploading(false);
        toast.success('Analysis completed!', { id: 'upload' });
      }, 500);

    } catch (err) {
      console.error('Analysis error:', err);
      setError(err.message || 'Failed to analyze file');
      setUploading(false);
      toast.error(err.message || 'Failed to analyze file', { id: 'upload' });
    }
  };

  return (
    <Box sx={{ minHeight: '100vh', backgroundColor: 'background.default', py: 4 }}>
      <Toaster position="top-right" />
      
      <Container maxWidth="xl">
        {/* Header */}
        <Paper
          elevation={0}
          sx={{
            p: 4,
            mb: 4,
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            borderRadius: 2
          }}
        >
          <Typography variant="h3" component="h1" gutterBottom>
            🤖 AI Data Analyzer
          </Typography>
          <Typography variant="h6">
            Upload your dataset and get AI-powered insights, automated cleaning, and beautiful visualizations
          </Typography>
        </Paper>

        {/* File Upload Section */}
        <FileUpload
          onFileSelect={handleFileSelect}
          uploading={uploading}
          uploadProgress={uploadProgress}
          error={error}
        />

        {/* Loading State */}
        {uploading && uploadProgress === 100 && (
          <Box sx={{ display: 'flex', justifyContent: 'center', my: 4 }}>
            <CircularProgress size={60} />
          </Box>
        )}

        {/* Results Section */}
        {results && !uploading && (
          <>
            <ResultsDisplay results={results} />
            <ChartViewer charts={results.charts} />
          </>
        )}

        {/* Empty State */}
        {!results && !uploading && !error && (
          <Paper sx={{ p: 6, textAlign: 'center', backgroundColor: 'action.hover' }}>
            <Typography variant="h5" color="text.secondary" gutterBottom>
              Ready to analyze your data
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Upload a CSV or Excel file to get started
            </Typography>
          </Paper>
        )}
      </Container>
    </Box>
  );
};

export default DataAnalyzer;


