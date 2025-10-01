import React, { useCallback, useState } from 'react';
import { Box, Typography, Paper, LinearProgress, Alert } from '@mui/material';
import { CloudUpload, Description } from '@mui/icons-material';
import { useDropzone } from 'react-dropzone';

const FileUpload = ({ onFileSelect, uploading, uploadProgress, error }) => {
  const [selectedFile, setSelectedFile] = useState(null);

  const onDrop = useCallback((acceptedFiles, rejectedFiles) => {
    if (rejectedFiles.length > 0) {
      const rejection = rejectedFiles[0];
      if (rejection.errors[0].code === 'file-too-large') {
        alert('File is too large. Maximum size is 10MB.');
      } else if (rejection.errors[0].code === 'file-invalid-type') {
        alert('Invalid file type. Please upload CSV or Excel files.');
      }
      return;
    }

    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      setSelectedFile(file);
      onFileSelect(file);
    }
  }, [onFileSelect]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.ms-excel': ['.xls'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx']
    },
    maxSize: 10 * 1024 * 1024, // 10MB
    multiple: false,
    disabled: uploading
  });

  return (
    <Box sx={{ width: '100%', maxWidth: 800, mx: 'auto', my: 4 }}>
      <Paper
        {...getRootProps()}
        sx={{
          p: 4,
          textAlign: 'center',
          cursor: uploading ? 'default' : 'pointer',
          backgroundColor: isDragActive ? 'action.hover' : 'background.paper',
          border: '2px dashed',
          borderColor: isDragActive ? 'primary.main' : 'divider',
          transition: 'all 0.3s ease',
          '&:hover': {
            borderColor: uploading ? 'divider' : 'primary.main',
            backgroundColor: uploading ? 'background.paper' : 'action.hover'
          }
        }}
      >
        <input {...getInputProps()} />
        
        <CloudUpload sx={{ fontSize: 80, color: 'primary.main', mb: 2 }} />
        
        <Typography variant="h5" gutterBottom>
          {isDragActive ? 'Drop your file here' : 'Upload Your Dataset'}
        </Typography>
        
        <Typography variant="body1" color="text.secondary" paragraph>
          Drag and drop your CSV or Excel file here, or click to browse
        </Typography>
        
        <Typography variant="body2" color="text.secondary">
          Supported formats: .csv, .xlsx, .xls (Max 10MB)
        </Typography>

        {selectedFile && !uploading && (
          <Box sx={{ mt: 3, p: 2, backgroundColor: 'action.selected', borderRadius: 1 }}>
            <Description sx={{ mr: 1, verticalAlign: 'middle' }} />
            <Typography variant="body2" display="inline">
              Selected: <strong>{selectedFile.name}</strong> ({(selectedFile.size / 1024).toFixed(2)} KB)
            </Typography>
          </Box>
        )}

        {uploading && (
          <Box sx={{ mt: 3 }}>
            <Typography variant="body2" color="text.secondary" gutterBottom>
              Analyzing your data... {uploadProgress}%
            </Typography>
            <LinearProgress variant="determinate" value={uploadProgress} sx={{ mt: 1 }} />
          </Box>
        )}
      </Paper>

      {error && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {error}
        </Alert>
      )}
    </Box>
  );
};

export default FileUpload;


