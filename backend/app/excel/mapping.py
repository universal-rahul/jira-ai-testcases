"""Excel column mapping configuration."""
from typing import Dict, Any, List
from app.llm.schemas import TestCase


class ExcelMapping:
    """Mapping configuration for test cases to Excel columns."""
    
    # Column mapping: TestCase field -> Excel column
    # Updated to match user's template structure
    COLUMN_MAPPING = {
        "id": "A",                    # Sl.No.
        "acceptance_criteria": "B",   # Acceptance Criteria
        "scenario": "C",              # Scenarios
        "steps": "D",                 # Test Steps
        "test_data": "E",             # Test Data
        "expected_results": "F",      # Expected Results
        "actual_results": "G",        # Actual Results (Pass/Fail)
        "test_coverage": "H",         # Test Coverage Unit/Integration/E2E/Manual
        "qa_proof": "I"               # QA Proof (Optional)
    }
    
    # Column headers (matching user's template)
    COLUMN_HEADERS = {
        "A": "Sl.No.",
        "B": "Acceptance Criteria",
        "C": "Scenarios",
        "D": "Test Steps",
        "E": "Test Data",
        "F": "Expected Results",
        "G": "Actual Results (Pass/Fail)",
        "H": "Test Coverage Unit/Integration/E2E/Manual",
        "I": "QA Proof (Optional for automated scenarios)"
    }
    
    # Starting row for data (assuming row 1 is headers)
    DATA_START_ROW = 2
    
    @staticmethod
    def format_field_value(field_name: str, value: Any) -> str:
        """Format field value for Excel."""
        if value is None:
            return ""
        
        # Handle list fields
        if isinstance(value, list):
            # Join list items with newlines
            return "\n".join([str(item) for item in value])
        
        # Handle dict fields
        if isinstance(value, dict):
            # Skip references field
            if field_name == "references":
                return ""
            return str(value)
        
        # Handle enum values
        if hasattr(value, "value"):
            return value.value
        
        return str(value)
    
    @staticmethod
    def prepare_row_data(testcase: TestCase) -> Dict[str, str]:
        """Prepare test case data for Excel row."""
        row_data = {}
        
        # Map test case fields to Excel columns
        row_data["A"] = testcase.id  # Sl.No.
        row_data["B"] = testcase.acceptance_criteria  # Acceptance Criteria
        row_data["C"] = testcase.scenario  # Scenarios
        row_data["D"] = ExcelMapping.format_field_value("steps", testcase.steps)  # Test Steps
        row_data["E"] = ExcelMapping.format_field_value("test_data", testcase.test_data)  # Test Data
        row_data["F"] = ExcelMapping.format_field_value("expected_results", testcase.expected_results)  # Expected Results
        row_data["G"] = ""  # Actual Results - left blank for manual fill
        row_data["H"] = testcase.test_coverage  # Test Coverage
        row_data["I"] = ""  # QA Proof - optional, left blank
        
        return row_data
    
    @staticmethod
    def get_column_widths() -> Dict[str, int]:
        """Get recommended column widths."""
        return {
            "A": 10,   # Sl.No.
            "B": 40,   # Acceptance Criteria
            "C": 40,   # Scenarios
            "D": 50,   # Test Steps
            "E": 30,   # Test Data
            "F": 50,   # Expected Results
            "G": 20,   # Actual Results
            "H": 25,   # Test Coverage
            "I": 25    # QA Proof
        }
