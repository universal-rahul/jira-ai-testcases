import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Checkbox,
  FormControlLabel,
  Box,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Chip,
  TextField,
  Button,
  Divider,
  Grid
} from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import { TestCase } from '../types/testcase';

interface TestcaseListProps {
  testcases: TestCase[];
  groupedTestcases: Record<string, TestCase[]>;
  onSelectionChange: (selected: TestCase[]) => void;
}

export const TestcaseList: React.FC<TestcaseListProps> = ({
  testcases,
  groupedTestcases,
  onSelectionChange
}) => {
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  const [searchTerm, setSearchTerm] = useState('');
  const [filteredGroups, setFilteredGroups] = useState<Record<string, TestCase[]>>({});

  useEffect(() => {
    // Filter testcases based on search
    const filtered: Record<string, TestCase[]> = {};
    
    Object.entries(groupedTestcases).forEach(([type, cases]) => {
      const filteredCases = cases.filter(tc =>
        tc.scenario.toLowerCase().includes(searchTerm.toLowerCase()) ||
        tc.acceptance_criteria.toLowerCase().includes(searchTerm.toLowerCase()) ||
        tc.id.toLowerCase().includes(searchTerm.toLowerCase())
      );
      
      if (filteredCases.length > 0) {
        filtered[type] = filteredCases;
      }
    });
    
    setFilteredGroups(filtered);
  }, [searchTerm, groupedTestcases]);

  useEffect(() => {
    // Update parent with selected testcases
    const selected = testcases.filter(tc => selectedIds.has(tc.id));
    onSelectionChange(selected);
  }, [selectedIds, testcases, onSelectionChange]);

  const handleToggleTestCase = (id: string) => {
    const newSelected = new Set(selectedIds);
    if (newSelected.has(id)) {
      newSelected.delete(id);
    } else {
      newSelected.add(id);
    }
    setSelectedIds(newSelected);
  };

  const handleToggleGroup = (groupCases: TestCase[]) => {
    const groupIds = groupCases.map(tc => tc.id);
    const allSelected = groupIds.every(id => selectedIds.has(id));
    
    const newSelected = new Set(selectedIds);
    if (allSelected) {
      groupIds.forEach(id => newSelected.delete(id));
    } else {
      groupIds.forEach(id => newSelected.add(id));
    }
    setSelectedIds(newSelected);
  };

  const handleSelectAll = () => {
    setSelectedIds(new Set(testcases.map(tc => tc.id)));
  };

  const handleDeselectAll = () => {
    setSelectedIds(new Set());
  };


  const getTypeColor = (type: string) => {
    switch(type) {
      case 'Functional': return '#4caf50';
      case 'Negative': return '#f44336';
      case 'Edge': return '#ff9800';
      case 'NonFunctional': return '#9c27b0';
      default: return '#757575';
    }
  };

  return (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          Step 4: Select Test Cases
        </Typography>

        <Box sx={{ mb: 3 }}>
          <TextField
            fullWidth
            variant="outlined"
            placeholder="Search test cases..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            sx={{ mb: 2 }}
          />

          <Box sx={{ display: 'flex', gap: 1 }}>
            <Button variant="outlined" onClick={handleSelectAll}>
              Select All
            </Button>
            <Button variant="outlined" onClick={handleDeselectAll}>
              Deselect All
            </Button>
            <Box sx={{ ml: 'auto' }}>
              <Chip 
                label={`${selectedIds.size} / ${testcases.length} selected`}
                color="primary"
                variant="outlined"
              />
            </Box>
          </Box>
        </Box>

        <Box>
          {Object.entries(filteredGroups).map(([type, cases]) => {
            const groupSelected = cases.filter(tc => selectedIds.has(tc.id)).length;
            const groupTotal = cases.length;
            
            return (
              <Accordion key={type} defaultExpanded>
                <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, width: '100%' }}>
                    <FormControlLabel
                      onClick={(e) => e.stopPropagation()}
                      control={
                        <Checkbox
                          checked={groupSelected === groupTotal && groupTotal > 0}
                          indeterminate={groupSelected > 0 && groupSelected < groupTotal}
                          onChange={() => handleToggleGroup(cases)}
                        />
                      }
                      label=""
                    />
                    <Chip
                      label={type}
                      sx={{ 
                        backgroundColor: getTypeColor(type),
                        color: 'white'
                      }}
                    />
                    <Typography variant="body2" color="text.secondary">
                      {groupSelected} / {groupTotal} selected
                    </Typography>
                  </Box>
                </AccordionSummary>
                
                <AccordionDetails>
                  <Box sx={{ pl: 2 }}>
                    {cases.map((tc) => (
                      <Box key={tc.id} sx={{ mb: 2 }}>
                        <FormControlLabel
                          control={
                            <Checkbox
                              checked={selectedIds.has(tc.id)}
                              onChange={() => handleToggleTestCase(tc.id)}
                            />
                          }
                          label={
                            <Box sx={{ ml: 1 }}>
                              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                <Typography variant="subtitle1">
                                  #{tc.id}: {tc.scenario}
                                </Typography>
                                <Chip
                                  label={tc.test_coverage}
                                  size="small"
                                  color="primary"
                                />
                              </Box>
                              
                              <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
                                <strong>Acceptance Criteria:</strong> {tc.acceptance_criteria}
                              </Typography>
                              
                              <Grid container spacing={1} sx={{ mt: 0.5 }}>
                                <Grid item xs={12} sm={6}>
                                  <Typography variant="caption" color="text.secondary">
                                    Steps: {tc.steps.length} | Test Data: {tc.test_data.length} items
                                  </Typography>
                                </Grid>
                              </Grid>
                            </Box>
                          }
                        />
                        <Divider sx={{ mt: 1 }} />
                      </Box>
                    ))}
                  </Box>
                </AccordionDetails>
              </Accordion>
            );
          })}
        </Box>

        {Object.keys(filteredGroups).length === 0 && (
          <Typography variant="body2" color="text.secondary" align="center" sx={{ mt: 3 }}>
            No test cases match your search criteria
          </Typography>
        )}
      </CardContent>
    </Card>
  );
};
