"""Test case generator using LLM."""
import json
from typing import Dict, Any, List, Optional
from app.core.config import get_settings
from app.core.errors import LLMException
from app.core.logging import get_logger
from app.llm.openai_responses_client import OpenAIResponsesClient
from app.llm.prompts import (
    SYSTEM_PROMPT,
    REQUIREMENTS_UNDERSTANDING_PROMPT,
    SCENARIO_EXPANSION_PROMPT,
    FINAL_TESTCASES_PROMPT
)
from app.llm.schemas import TestCase, TestCaseType, GenerationResponse
from app.llm.json_repair import JSONRepair
from app.storage.cache import DocumentCache


logger = get_logger(__name__)
settings = get_settings()


class TestCaseGenerator:
    """Generate test cases using LLM."""
    
    def __init__(self):
        """Initialize generator."""
        self.llm_client = OpenAIResponsesClient()
        self.cache = DocumentCache()
    
    async def generate_testcases(
        self,
        ticket: Dict[str, Any],
        doc_id: str,
        generation_config: Dict[str, Any]
    ) -> GenerationResponse:
        """Generate test cases through multi-step prompting."""
        try:
            # Get cached document text (optional - may be empty if user skipped upload)
            pdf_text = ""
            if doc_id:
                pdf_text = self.cache.get_document(doc_id) or ""
            
            if not pdf_text:
                logger.info("No document provided, generating test cases from JIRA ticket only")
            
            max_testcases = generation_config.get("max_testcases", 80)
            include_non_functional = generation_config.get("include_non_functional", True)
            
            # Step 1: Requirements Understanding
            logger.info("Step 1: Understanding requirements...")
            requirements = await self._understand_requirements(ticket, pdf_text)
            
            # Step 2: Scenario Expansion
            logger.info("Step 2: Expanding scenarios...")
            scenarios = await self._expand_scenarios(requirements, max_testcases)
            
            # Step 3: Generate Final Test Cases
            logger.info("Step 3: Generating detailed test cases...")
            testcases = await self._generate_final_testcases(
                scenarios, requirements, max_testcases
            )
            
            # Validate and clean test cases
            valid_testcases = JSONRepair.validate_testcases(testcases)
            
            # Remove non-functional if not requested
            if not include_non_functional:
                valid_testcases = [
                    tc for tc in valid_testcases 
                    if tc.get("type") != "NonFunctional"
                ]
            
            # Group by type
            grouped = self._group_by_type(valid_testcases)
            
            # Convert to Pydantic models
            testcase_models = [TestCase(**tc) for tc in valid_testcases]
            
            return GenerationResponse(
                testcases=testcase_models,
                grouped_testcases=grouped,
                metadata={
                    "total_count": len(testcase_models),
                    "type_distribution": {
                        type_name: len(cases) 
                        for type_name, cases in grouped.items()
                    }
                }
            )
            
        except Exception as e:
            logger.error(f"Test case generation failed: {str(e)}")
            if isinstance(e, LLMException):
                raise
            raise LLMException(f"Generation failed: {str(e)}")
    
    async def _understand_requirements(
        self,
        ticket: Dict[str, Any],
        pdf_text: str
    ) -> Dict[str, Any]:
        """Step 1: Understand requirements from ticket and PDF."""
        prompt = REQUIREMENTS_UNDERSTANDING_PROMPT.format(
            ticket_id=ticket.get("ticket_id", ""),
            summary=ticket.get("summary", ""),
            description=ticket.get("description", ""),
            acceptance_criteria=ticket.get("acceptance_criteria", ""),
            workflow_text=pdf_text[:8000]  # Limit text length
        )
        
        combined_prompt = f"{SYSTEM_PROMPT}\n\n{prompt}"
        result = await self.llm_client.generate_json_response(
            prompt=combined_prompt,
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens
        )
        
        return result
    
    async def _expand_scenarios(
        self,
        requirements: Dict[str, Any],
        max_testcases: int
    ) -> Dict[str, Any]:
        """Step 2: Expand test scenarios."""
        requirements_summary = json.dumps(requirements, indent=2)
        
        prompt = SCENARIO_EXPANSION_PROMPT.format(
            requirements_summary=requirements_summary,
            max_testcases=max_testcases
        )
        
        combined_prompt = f"{SYSTEM_PROMPT}\n\n{prompt}"
        result = await self.llm_client.generate_json_response(
            prompt=combined_prompt,
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens
        )
        
        return result
    
    async def _generate_final_testcases(
        self,
        scenarios: Dict[str, Any],
        requirements: Dict[str, Any],
        max_testcases: int
    ) -> List[Dict[str, Any]]:
        """Step 3: Generate final detailed test cases."""
        scenarios_text = json.dumps(scenarios, indent=2)
        requirements_summary = json.dumps(requirements, indent=2)
        
        prompt = FINAL_TESTCASES_PROMPT.format(
            scenarios=scenarios_text,
            requirements_summary=requirements_summary,
            max_testcases=max_testcases
        )
        
        combined_prompt = f"{SYSTEM_PROMPT}\n\n{prompt}"
        result = await self.llm_client.generate_json_response(
            prompt=combined_prompt,
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens
        )
        
        # Ensure result is a list
        if isinstance(result, dict):
            if "testcases" in result:
                result = result["testcases"]
            elif "test_cases" in result:
                result = result["test_cases"]
            else:
                result = [result]
        
        return result
    
    def _group_by_type(
        self,
        testcases: List[Dict[str, Any]]
    ) -> Dict[str, List[TestCase]]:
        """Group test cases by type."""
        grouped = {
            "Functional": [],
            "Negative": [],
            "Edge": [],
            "NonFunctional": []
        }
        
        for tc in testcases:
            tc_type = tc.get("type", "Functional")
            if tc_type in grouped:
                grouped[tc_type].append(TestCase(**tc))
        
        # Remove empty groups
        return {k: v for k, v in grouped.items() if v}
