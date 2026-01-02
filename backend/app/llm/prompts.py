"""Prompt templates for LLM test case generation."""

SYSTEM_PROMPT = """You are an expert QA Test Engineer specializing in comprehensive test case generation.
You analyze requirements and generate detailed, actionable test cases covering all testing types.
You always respond with valid JSON only, no markdown or explanations."""

REQUIREMENTS_UNDERSTANDING_PROMPT = """Analyze the following JIRA ticket and any provided workflow documentation to extract testable requirements.

JIRA Ticket:
- ID: {ticket_id}
- Summary: {summary}
- Description: {description}
- Acceptance Criteria: {acceptance_criteria}

Workflow Documentation (if provided):
{workflow_text}

Note: If no workflow documentation is provided, focus on generating test cases based on the JIRA ticket information only.

Provide a JSON response with the following structure:
{{
  "testable_requirements": [
    "requirement 1",
    "requirement 2"
  ],
  "key_features": ["feature1", "feature2"],
  "business_rules": ["rule1", "rule2"],
  "user_flows": ["flow1", "flow2"]
}}"""

SCENARIO_EXPANSION_PROMPT = """Based on these testable requirements, generate test scenarios covering:
1. Functional testing (happy path)
2. Negative testing (invalid inputs, error conditions)
3. Edge cases (boundary values, special characters, limits)
4. Non-functional testing (performance, security, usability)

Requirements Summary:
{requirements_summary}

Generate scenarios in this JSON format:
{{
  "functional_scenarios": [
    {{"title": "scenario", "description": "details"}}
  ],
  "negative_scenarios": [
    {{"title": "scenario", "description": "details"}}
  ],
  "edge_scenarios": [
    {{"title": "scenario", "description": "details"}}
  ],
  "non_functional_scenarios": [
    {{"title": "scenario", "description": "details"}}
  ]
}}

Maximum {max_testcases} total scenarios."""

FINAL_TESTCASES_PROMPT = """Generate detailed test cases for the following scenarios.

Scenarios:
{scenarios}

Requirements Context:
{requirements_summary}

Generate test cases in this exact JSON format:
[
  {{
    "id": "1",
    "type": "Functional",
    "acceptance_criteria": "The acceptance criteria being tested",
    "scenario": "Test scenario description",
    "steps": ["Step 1: action", "Step 2: action"],
    "test_data": ["test data item 1", "test data item 2"],
    "expected_results": ["Expected: result 1", "Expected: result 2"],
    "test_coverage": "Manual",
    "references": {{
      "jira_fields_used": ["summary", "description"],
      "pdf_sections_used": ["section name"]
    }}
  }}
]

Rules:
- Use only these types: Functional, Negative, Edge, NonFunctional
- Use only these test_coverage values: Unit, Integration, E2E, Manual
- id should be sequential numbers: 1, 2, 3, etc.
- acceptance_criteria should describe what requirement is being validated
- scenario should be a clear description of the test scenario
- Steps should be actionable
- Expected results should be verifiable
- No markdown formatting in any field
- Maximum {max_testcases} test cases total"""

JSON_REPAIR_PROMPT = """The following JSON is invalid. Fix it to be valid JSON matching this schema:

Schema:
[
  {{
    "id": "string (sequential number)",
    "type": "Functional|Negative|Edge|NonFunctional",
    "acceptance_criteria": "string",
    "scenario": "string",
    "steps": ["string"],
    "test_data": ["string"],
    "expected_results": ["string"],
    "test_coverage": "Unit|Integration|E2E|Manual",
    "references": {{
      "jira_fields_used": ["string"],
      "pdf_sections_used": ["string"]
    }}
  }}
]

Invalid JSON:
{invalid_json}

Return only the fixed valid JSON array."""
