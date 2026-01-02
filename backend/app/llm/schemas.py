"""LLM schemas for test case generation."""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class TestCaseType(str, Enum):
    """Test case types."""
    FUNCTIONAL = "Functional"
    NEGATIVE = "Negative"
    EDGE = "Edge"
    NON_FUNCTIONAL = "NonFunctional"


class TestCoverage(str, Enum):
    """Test coverage types."""
    UNIT = "Unit"
    INTEGRATION = "Integration"
    E2E = "E2E"
    MANUAL = "Manual"


class TestCaseReferences(BaseModel):
    """References for test case generation."""
    jira_fields_used: List[str] = Field(default_factory=list)
    pdf_sections_used: List[str] = Field(default_factory=list)


class TestCase(BaseModel):
    """Test case schema - updated to match user's Excel template."""
    id: str = Field(..., description="Serial number (e.g., 1, 2, 3)")
    type: TestCaseType = Field(..., description="Type of test case")
    acceptance_criteria: str = Field(..., description="Acceptance criteria being tested")
    scenario: str = Field(..., description="Test scenario description")
    steps: List[str] = Field(..., description="Test execution steps")
    test_data: List[str] = Field(default_factory=list, description="Test data required")
    expected_results: List[str] = Field(..., description="Expected results")
    test_coverage: TestCoverage = Field(default=TestCoverage.MANUAL, description="Test coverage type")
    references: TestCaseReferences = Field(default_factory=TestCaseReferences)
    
    class Config:
        use_enum_values = True


class GenerationRequest(BaseModel):
    """Request for test case generation."""
    ticket: Dict[str, Any] = Field(..., description="Normalized JIRA ticket data")
    doc_id: str = Field(..., description="Document ID for cached PDF text")
    generation_config: Dict[str, Any] = Field(
        default_factory=lambda: {
            "max_testcases": 80,
            "include_non_functional": True
        }
    )


class GenerationResponse(BaseModel):
    """Response from test case generation."""
    testcases: List[TestCase] = Field(..., description="Generated test cases")
    grouped_testcases: Dict[str, List[TestCase]] = Field(
        default_factory=dict,
        description="Test cases grouped by type"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Generation metadata"
    )
