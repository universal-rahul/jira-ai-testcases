import React, { useState } from 'react';
import {
  Button,
  Box,
  CircularProgress,
  Alert,
  Card,
  CardContent,
  Typography,
  Chip
} from '@mui/material';
import DownloadIcon from '@mui/icons-material/Download';
import TableChartIcon from '@mui/icons-material/TableChart';
import { TestCase } from '../types/testcase';
import apiClient from '../api/client';

interface GenerateExcelButtonProps {
  selectedTestcases: TestCase[];
  disabled?: boolean;
}

export const GenerateExcelButton: React.FC<GenerateExcelButtonProps> = ({
  selectedTestcases,
  disabled = false
}) => {
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const handleGenerateExcel = async () => {
    if (selectedTestcases.length === 0) {
      setError('Please select at least one test case');
      return;
    }

    setGenerating(true);
    setError(null);
    setSuccess(false);

    try {
      const blob = await apiClient.generateExcel(selectedTestcases);
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `testcases_${Date.now()}.xlsx`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      
      setSuccess(true);
      setTimeout(() => setSuccess(false), 5000);
    } catch (err: any) {
      setError(err.response?.data?.message || 'Failed to generate Excel file');
    } finally {
      setGenerating(false);
    }
  };

  const getTypeDistribution = () => {
    const distribution: Record<string, number> = {};
    selectedTestcases.forEach(tc => {
      distribution[tc.type] = (distribution[tc.type] || 0) + 1;
    });
    return distribution;
  };

  const distribution = getTypeDistribution();

  return (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          Step 5: Generate Excel File
        </Typography>

        <Box sx={{ mb: 2 }}>
          <Typography variant="body2" color="text.secondary" gutterBottom>
            Selected Test Cases Summary:
          </Typography>
          
          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mb: 2 }}>
            <Chip 
              label={`Total: ${selectedTestcases.length}`}
              color="primary"
              variant="outlined"
            />
            {Object.entries(distribution).map(([type, count]) => (
              <Chip
                key={type}
                label={`${type}: ${count}`}
                size="small"
                variant="filled"
              />
            ))}
          </Box>
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {success && (
          <Alert severity="success" sx={{ mb: 2 }}>
            Excel file generated and downloaded successfully!
          </Alert>
        )}

        <Button
          variant="contained"
          fullWidth
          onClick={handleGenerateExcel}
          disabled={
            disabled || 
            generating || 
            selectedTestcases.length === 0
          }
          startIcon={generating ? <CircularProgress size={20} /> : <DownloadIcon />}
          endIcon={<TableChartIcon />}
          sx={{ height: 48 }}
          color="success"
        >
          {generating 
            ? 'Generating Excel...' 
            : `Generate Excel (${selectedTestcases.length} test cases)`}
        </Button>

        {selectedTestcases.length === 0 && (
          <Typography 
            variant="caption" 
            color="text.secondary" 
            sx={{ display: 'block', mt: 1, textAlign: 'center' }}
          >
            Select test cases from Step 4 to generate Excel file
          </Typography>
        )}
      </CardContent>
    </Card>
  );
};
