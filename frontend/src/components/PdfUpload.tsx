import { useState } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Button,
  Box,
  Alert,
  LinearProgress,
  Chip
} from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import SkipNextIcon from '@mui/icons-material/SkipNext';
import apiClient from '../api/client';

interface PdfUploadProps {
  onPdfParsed: (docId: string | null) => void;
  disabled?: boolean;
}

// Supported file types
const SUPPORTED_TYPES = [
  'application/pdf',
  'text/plain',
  'text/markdown',
];
const SUPPORTED_EXTENSIONS = ['.pdf', '.txt', '.text', '.md', '.markdown'];
const MAX_FILE_SIZE_MB = 15;

export const PdfUpload: React.FC<PdfUploadProps> = ({ onPdfParsed, disabled = false }) => {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [skipped, setSkipped] = useState(false);
  const [docId, setDocId] = useState<string | null>(null);

  const isValidFile = (selectedFile: File): boolean => {
    const extension = selectedFile.name.toLowerCase().slice(selectedFile.name.lastIndexOf('.'));
    return SUPPORTED_EXTENSIONS.includes(extension) || SUPPORTED_TYPES.includes(selectedFile.type);
  };

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = event.target.files?.[0];
    if (selectedFile && isValidFile(selectedFile)) {
      if (selectedFile.size > MAX_FILE_SIZE_MB * 1024 * 1024) {
        setError(`File size exceeds ${MAX_FILE_SIZE_MB}MB limit`);
        return;
      }
      setFile(selectedFile);
      setError(null);
      setSuccess(false);
      setSkipped(false);
    } else if (selectedFile) {
      setError(`Please select a valid file (${SUPPORTED_EXTENSIONS.join(', ')})`);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    setError(null);

    try {
      const result = await apiClient.parsePDF(file);
      setDocId(result.doc_id);
      setSuccess(true);
      setSkipped(false);
      onPdfParsed(result.doc_id);
    } catch (err: any) {
      setError(err.response?.data?.message || err.response?.data?.detail?.message || 'Failed to parse document');
    } finally {
      setUploading(false);
    }
  };

  const handleSkip = () => {
    setSkipped(true);
    setSuccess(false);
    setFile(null);
    setDocId(null);
    onPdfParsed(null);
  };

  return (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          Step 2: Upload Workflow Document (Optional)
        </Typography>
        
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          Upload a PDF or text file containing workflow/business rules. 
          This step is optional - you can skip it if not needed.
        </Typography>

        <Box sx={{ mt: 2 }}>
          <input
            type="file"
            accept=".pdf,.txt,.text,.md,.markdown"
            onChange={handleFileChange}
            style={{ display: 'none' }}
            id="pdf-upload-input"
            disabled={disabled || uploading}
          />
          
          <label htmlFor="pdf-upload-input">
            <Button
              variant="outlined"
              component="span"
              startIcon={<CloudUploadIcon />}
              disabled={disabled || uploading}
              fullWidth
              sx={{ mb: 2 }}
            >
              Choose File (PDF, TXT, MD - Max {MAX_FILE_SIZE_MB}MB)
            </Button>
          </label>

          {file && (
            <Box sx={{ mb: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
              <Typography variant="body2">Selected:</Typography>
              <Chip label={file.name} size="small" />
              <Typography variant="caption" color="text.secondary">
                ({(file.size / 1024 / 1024).toFixed(2)} MB)
              </Typography>
            </Box>
          )}

          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}

          {success && (
            <Alert 
              severity="success" 
              icon={<CheckCircleIcon />}
              sx={{ mb: 2 }}
            >
              Document parsed successfully! Document ID: {docId}
            </Alert>
          )}

          {skipped && (
            <Alert 
              severity="info" 
              icon={<SkipNextIcon />}
              sx={{ mb: 2 }}
            >
              Workflow document upload skipped. Test cases will be generated from JIRA ticket only.
            </Alert>
          )}

          {uploading && (
            <Box sx={{ mb: 2 }}>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Parsing document...
              </Typography>
              <LinearProgress />
            </Box>
          )}

          <Box sx={{ display: 'flex', gap: 2 }}>
            <Button
              variant="contained"
              fullWidth
              onClick={handleUpload}
              disabled={!file || uploading || disabled || success}
              sx={{ height: 48 }}
            >
              Parse Document
            </Button>
            
            <Button
              variant="outlined"
              color="secondary"
              onClick={handleSkip}
              disabled={uploading || disabled || skipped}
              startIcon={<SkipNextIcon />}
              sx={{ height: 48, minWidth: 120 }}
            >
              Skip
            </Button>
          </Box>
        </Box>
      </CardContent>
    </Card>
  );
};
