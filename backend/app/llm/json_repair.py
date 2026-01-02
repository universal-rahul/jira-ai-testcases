"""JSON repair utilities."""
import json
import re
from typing import Any, List, Optional
from app.core.logging import get_logger

logger = get_logger(__name__)


class JSONRepair:
    """Utilities for repairing invalid JSON."""
    
    @staticmethod
    def repair_json(invalid_json: str) -> Optional[Any]:
        """Attempt to repair invalid JSON."""
        try:
            # First, try to parse as-is
            return json.loads(invalid_json)
        except json.JSONDecodeError:
            pass
        
        # Try various repair strategies
        repaired = invalid_json
        
        # Remove any markdown code blocks
        repaired = re.sub(r'```json?\s*', '', repaired)
        repaired = re.sub(r'```\s*$', '', repaired)
        
        # Fix common issues
        repaired = JSONRepair._fix_trailing_commas(repaired)
        repaired = JSONRepair._fix_quotes(repaired)
        repaired = JSONRepair._fix_escape_sequences(repaired)
        repaired = JSONRepair._ensure_array_brackets(repaired)
        
        try:
            return json.loads(repaired)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to repair JSON: {e}")
            return None
    
    @staticmethod
    def _fix_trailing_commas(text: str) -> str:
        """Remove trailing commas before closing brackets/braces."""
        # Remove comma before closing bracket
        text = re.sub(r',\s*\]', ']', text)
        # Remove comma before closing brace
        text = re.sub(r',\s*\}', '}', text)
        return text
    
    @staticmethod
    def _fix_quotes(text: str) -> str:
        """Fix quote issues."""
        # Replace single quotes with double quotes (careful with apostrophes)
        # This is a simplified approach
        text = re.sub(r"(\w)'(\w)", r"\1APOSTROPHE\2", text)  # Protect apostrophes
        text = text.replace("'", '"')
        text = text.replace("APOSTROPHE", "'")  # Restore apostrophes
        return text
    
    @staticmethod
    def _fix_escape_sequences(text: str) -> str:
        """Fix escape sequence issues."""
        # Fix unescaped quotes inside strings
        # This is complex and requires careful handling
        # For now, just ensure backslashes are properly escaped
        text = re.sub(r'\\(?!["\\/bfnrt])', r'\\\\', text)
        return text
    
    @staticmethod
    def _ensure_array_brackets(text: str) -> str:
        """Ensure JSON starts and ends with array brackets if needed."""
        text = text.strip()
        if text and not text.startswith('[') and text.startswith('{'):
            # Check if it's meant to be an array
            if '"id"' in text and '"type"' in text and '"steps"' in text:
                text = '[' + text
                if not text.endswith(']'):
                    text = text.rstrip('}') + '}]'
        return text
    
    @staticmethod
    def validate_testcases(testcases: List[Any]) -> List[Any]:
        """Validate and clean test cases."""
        valid_testcases = []
        
        for idx, tc in enumerate(testcases):
            if not isinstance(tc, dict):
                continue
            
            # Ensure required fields
            required_fields = ['id', 'type', 'steps', 'expected_results']
            if not all(field in tc for field in required_fields):
                continue
            
            # Validate type
            valid_types = ['Functional', 'Negative', 'Edge', 'NonFunctional']
            if tc.get('type') not in valid_types:
                tc['type'] = 'Functional'
            
            # Validate test_coverage
            valid_coverage = ['Unit', 'Integration', 'E2E', 'Manual']
            if tc.get('test_coverage') not in valid_coverage:
                tc['test_coverage'] = 'Manual'
            
            # Ensure id is sequential
            tc['id'] = str(idx + 1)
            
            # Ensure acceptance_criteria and scenario exist
            if 'acceptance_criteria' not in tc:
                tc['acceptance_criteria'] = tc.get('title', '') or tc.get('scenario', '')
            if 'scenario' not in tc:
                tc['scenario'] = tc.get('title', '') or tc.get('acceptance_criteria', '')
            
            # Ensure lists for list fields
            list_fields = ['test_data', 'steps', 'expected_results']
            for field in list_fields:
                if field in tc and not isinstance(tc[field], list):
                    tc[field] = [tc[field]] if tc[field] else []
            
            # Ensure references
            if 'references' not in tc:
                tc['references'] = {
                    'jira_fields_used': [],
                    'pdf_sections_used': []
                }
            
            valid_testcases.append(tc)
        
        return valid_testcases
