import { useState } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  Button,
  Stepper,
  Step,
  StepLabel,
  CircularProgress,
  Alert
} from '@mui/material';
import AutoAwesomeIcon from '@mui/icons-material/AutoAwesome';
import { TicketForm } from '../components/TicketForm';
import { PdfUpload } from '../components/PdfUpload';
import { TestcaseList } from '../components/TestcaseList';
import { GenerateExcelButton } from '../components/GenerateExcelButton';
import { JIRATicket, TestCase, GenerationResponse } from '../types/testcase';
import apiClient from '../api/client';

export const Home: React.FC = () => {
  const [activeStep, setActiveStep] = useState(0);
  const [ticket, setTicket] = useState<JIRATicket | null>(null);
  const [docId, setDocId] = useState<string | null>(null);
  const [docStepCompleted, setDocStepCompleted] = useState(false);
  const [generationResponse, setGenerationResponse] = useState<GenerationResponse | null>(null);
  const [selectedTestcases, setSelectedTestcases] = useState<TestCase[]>([]);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const steps = ['Fetch JIRA Ticket', 'Upload Document (Optional)', 'Generate Test Cases', 'Select Test Cases', 'Generate Excel'];

  const handleTicketFetched = (fetchedTicket: JIRATicket) => {
    setTicket(fetchedTicket);
    setActiveStep(1);
  };

  const handlePdfParsed = (documentId: string | null) => {
    setDocId(documentId);
    setDocStepCompleted(true);
    setActiveStep(2);
  };

  const handleGenerateTestCases = async () => {
    if (!ticket) {
      setError('Please fetch a JIRA ticket first');
      return;
    }

    setGenerating(true);
    setError(null);

    try {
      const response = await apiClient.generateTestCases(ticket, docId);
      setGenerationResponse(response);
      setActiveStep(3);
    } catch (err: any) {
      setError(err.response?.data?.message || 'Failed to generate test cases');
    } finally {
      setGenerating(false);
    }
  };

  const handleSelectionChange = (selected: TestCase[]) => {
    setSelectedTestcases(selected);
    if (selected.length > 0 && activeStep === 3) {
      setActiveStep(4);
    }
  };

  const handleReset = () => {
    setActiveStep(0);
    setTicket(null);
    setDocId(null);
    setDocStepCompleted(false);
    setGenerationResponse(null);
    setSelectedTestcases([]);
    setError(null);
  };

  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      <Paper elevation={3} sx={{ p: 4, mb: 4 }}>
        <Typography variant="h3" align="center" gutterBottom>
          JIRA → AI Testcase → Excel Generator
        </Typography>
        <Typography variant="subtitle1" align="center" color="text.secondary">
          Generate comprehensive test cases from JIRA tickets and workflow documentation
        </Typography>
      </Paper>

      <Stepper activeStep={activeStep} sx={{ mb: 4 }}>
        {steps.map((label) => (
          <Step key={label}>
            <StepLabel>{label}</StepLabel>
          </Step>
        ))}
      </Stepper>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      <Grid container spacing={3}>
        {/* Step 1: Fetch JIRA Ticket */}
        <Grid item xs={12} md={6}>
          <TicketForm onTicketFetched={handleTicketFetched} />
          
          {ticket && (
            <Paper sx={{ p: 2, mt: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                Ticket Details:
              </Typography>
              <Typography variant="body2">
                <strong>ID:</strong> {ticket.ticket_id}
              </Typography>
              <Typography variant="body2">
                <strong>Summary:</strong> {ticket.summary}
              </Typography>
              {ticket.description && (
                <Typography variant="body2" sx={{ mt: 1 }}>
                  <strong>Description:</strong> {ticket.description.substring(0, 200)}...
                </Typography>
              )}
            </Paper>
          )}
        </Grid>

        {/* Step 2: Upload PDF */}
        <Grid item xs={12} md={6}>
          <PdfUpload 
            onPdfParsed={handlePdfParsed} 
            disabled={!ticket}
          />
        </Grid>

        {/* Step 3: Generate Test Cases */}
        {ticket && docStepCompleted && (
          <Grid item xs={12}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Step 3: Generate Test Cases
              </Typography>
              
              <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                {!generationResponse && (
                  <>
                    <Typography variant="body1" sx={{ mb: 2 }}>
                      Ready to generate AI test cases based on:
                    </Typography>
                    <Box sx={{ mb: 3 }}>
                      <Typography variant="body2">• JIRA Ticket: {ticket.ticket_id}</Typography>
                      <Typography variant="body2">• Document: {docId ? 'Uploaded and parsed' : 'Skipped (using JIRA only)'}</Typography>
                    </Box>
                    
                    <Button
                      variant="contained"
                      size="large"
                      onClick={handleGenerateTestCases}
                      disabled={generating}
                      startIcon={generating ? <CircularProgress size={20} /> : <AutoAwesomeIcon />}
                      sx={{ minWidth: 250 }}
                    >
                      {generating ? 'Generating...' : 'Generate Test Cases'}
                    </Button>
                  </>
                )}
                
                {generationResponse && (
                  <Alert severity="success" sx={{ width: '100%' }}>
                    Generated {generationResponse.testcases.length} test cases!
                    <Box sx={{ mt: 1 }}>
                      {Object.entries(generationResponse.metadata.type_distribution).map(([type, count]) => (
                        <Typography key={type} variant="caption" display="block">
                          {type}: {count} test cases
                        </Typography>
                      ))}
                    </Box>
                  </Alert>
                )}
              </Box>
            </Paper>
          </Grid>
        )}

        {/* Step 4: Select Test Cases */}
        {generationResponse && (
          <Grid item xs={12}>
            <TestcaseList
              testcases={generationResponse.testcases}
              groupedTestcases={generationResponse.grouped_testcases}
              onSelectionChange={handleSelectionChange}
            />
          </Grid>
        )}

        {/* Step 5: Generate Excel */}
        {generationResponse && selectedTestcases.length > 0 && (
          <Grid item xs={12}>
            <GenerateExcelButton selectedTestcases={selectedTestcases} />
          </Grid>
        )}

        {/* Reset Button */}
        {activeStep > 0 && (
          <Grid item xs={12}>
            <Box sx={{ display: 'flex', justifyContent: 'center', mt: 2 }}>
              <Button variant="outlined" onClick={handleReset}>
                Start New Session
              </Button>
            </Box>
          </Grid>
        )}
      </Grid>
    </Container>
  );
};
