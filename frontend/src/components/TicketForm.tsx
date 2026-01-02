import React, { useState, useEffect } from 'react';
import {
  TextField,
  Button,
  Box,
  Card,
  CardContent,
  Typography,
  CircularProgress,
  Alert
} from '@mui/material';
import { JIRATicket } from '../types/testcase';
import apiClient from '../api/client';

interface TicketFormProps {
  onTicketFetched: (ticket: JIRATicket) => void;
}

export const TicketForm: React.FC<TicketFormProps> = ({ onTicketFetched }) => {
  const [ticketId, setTicketId] = useState('');
  const [email, setEmail] = useState('');
  const [apiToken, setApiToken] = useState('');
  const [remember, setRemember] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  // On mount, autofill if remembered
  useEffect(() => {
    const saved = localStorage.getItem('jiraCredentials');
    if (saved) {
      try {
        const creds = JSON.parse(saved);
        setTicketId(creds.ticketId || '');
        setEmail(creds.email || '');
        setApiToken(creds.apiToken || '');
        setRemember(true);
      } catch {}
    }
  }, []);

  // Persist or clear credentials
  useEffect(() => {
    if (remember) {
      localStorage.setItem('jiraCredentials', JSON.stringify({ ticketId, email, apiToken }));
    } else {
      localStorage.removeItem('jiraCredentials');
    }
  }, [remember, ticketId, email, apiToken]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(false);
    setLoading(true);

    try {
      const ticket = await apiClient.fetchJiraTicket(ticketId, email, apiToken);
      onTicketFetched(ticket);
      setSuccess(true);
    } catch (err: any) {
      setError(err.response?.data?.message || 'Failed to fetch JIRA ticket');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          Step 1: Fetch JIRA Ticket
        </Typography>
        
        <Box component="form" onSubmit={handleSubmit} sx={{ mt: 2 }}>
          <TextField
            fullWidth
            label="JIRA Ticket ID"
            placeholder="e.g., ORANGE-50065"
            value={ticketId}
            onChange={(e) => setTicketId(e.target.value)}
            required
            disabled={loading}
            sx={{ mb: 2 }}
          />
          
          <TextField
            fullWidth
            label="JIRA Email"
            type="email"
            placeholder="user@company.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            disabled={loading}
            sx={{ mb: 2 }}
          />
          
          <TextField
            fullWidth
            label="JIRA API Token"
            type="password"
            value={apiToken}
            onChange={(e) => setApiToken(e.target.value)}
            required
            disabled={loading}
            sx={{ mb: 2 }}
          />
          
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}
          
          {success && (
            <Alert severity="success" sx={{ mb: 2 }}>
              Ticket fetched successfully!
            </Alert>
          )}
          
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
            <input
              type="checkbox"
              id="remember-me"
              checked={remember}
              onChange={(e) => setRemember(e.target.checked)}
              style={{ marginRight: 8 }}
              disabled={loading}
            />
            <label htmlFor="remember-me" style={{ fontSize: 14, color: '#555' }}>
              Remember Me (store credentials in browser)
            </label>
          </Box>

          <Button
            type="submit"
            variant="contained"
            fullWidth
            disabled={loading || !ticketId || !email || !apiToken}
            sx={{ height: 48 }}
          >
            {loading ? <CircularProgress size={24} /> : 'Fetch Ticket'}
          </Button>
        </Box>
      </CardContent>
    </Card>
  );
};
