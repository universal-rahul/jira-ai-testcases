export enum TestCaseType {
  FUNCTIONAL = "Functional",
  NEGATIVE = "Negative",
  EDGE = "Edge",
  NON_FUNCTIONAL = "NonFunctional"
}

export enum TestCoverage {
  UNIT = "Unit",
  INTEGRATION = "Integration",
  E2E = "E2E",
  MANUAL = "Manual"
}

export interface TestCaseReferences {
  jira_fields_used: string[];
  pdf_sections_used: string[];
}

export interface TestCase {
  id: string;
  type: TestCaseType;
  acceptance_criteria: string;
  scenario: string;
  steps: string[];
  test_data: string[];
  expected_results: string[];
  test_coverage: TestCoverage;
  references: TestCaseReferences;
}

export interface JIRATicket {
  ticket_id: string;
  summary: string;
  description: string;
  acceptance_criteria: string;
  raw: Record<string, any>;
}

export interface GenerationResponse {
  testcases: TestCase[];
  grouped_testcases: Record<string, TestCase[]>;
  metadata: {
    total_count: number;
    type_distribution: Record<string, number>;
  };
}
