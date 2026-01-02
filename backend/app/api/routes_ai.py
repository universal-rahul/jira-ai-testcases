"""AI generation API routes."""
from fastapi import APIRouter, HTTPException
from app.llm.schemas import GenerationRequest, GenerationResponse
from app.llm.generator import TestCaseGenerator
from app.core.errors import LLMException, create_error_response
from app.core.logging import get_logger


logger = get_logger(__name__)
router = APIRouter(prefix="/api/ai", tags=["AI"])


@router.post("/generate", response_model=GenerationResponse)
async def generate_testcases(request: GenerationRequest):
    """Generate test cases using AI."""
    try:
        logger.info(f"Generating test cases for ticket: {request.ticket.get('ticket_id')}")
        
        # Create generator
        generator = TestCaseGenerator()
        
        # Generate test cases
        response = await generator.generate_testcases(
            ticket=request.ticket,
            doc_id=request.doc_id,
            generation_config=request.generation_config
        )
        
        logger.info(f"Generated {len(response.testcases)} test cases")
        
        return response
        
    except LLMException as e:
        logger.error(f"LLM error: {e.message}")
        raise HTTPException(
            status_code=e.status_code,
            detail=create_error_response(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error generating test cases: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={"error": True, "message": f"Internal server error: {str(e)}"}
        )
