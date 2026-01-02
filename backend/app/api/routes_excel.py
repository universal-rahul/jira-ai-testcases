"""Excel generation API routes."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from typing import List, Optional
from pydantic import BaseModel
from app.excel.writer import ExcelWriter
from app.llm.schemas import TestCase
from app.core.errors import ExcelException, create_error_response
from app.core.logging import get_logger
import io


logger = get_logger(__name__)
router = APIRouter(prefix="/api/excel", tags=["Excel"])


class ExcelGenerationRequest(BaseModel):
    """Request for Excel generation."""
    selected_testcases: List[TestCase]
    template_name: Optional[str] = "testcase_template.xlsx"


@router.post("/generate")
async def generate_excel(request: ExcelGenerationRequest):
    """Generate Excel file from selected test cases."""
    try:
        if not request.selected_testcases:
            raise ExcelException("No test cases provided")
        
        logger.info(f"Generating Excel with {len(request.selected_testcases)} test cases")
        
        # Create Excel writer
        writer = ExcelWriter()
        
        # Generate Excel file
        excel_bytes = await writer.generate_excel(
            testcases=request.selected_testcases,
            template_name=request.template_name
        )
        
        # Return as file download
        return StreamingResponse(
            io.BytesIO(excel_bytes),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename=testcases_generated.xlsx"
            }
        )
        
    except ExcelException as e:
        logger.error(f"Excel error: {e.message}")
        raise HTTPException(
            status_code=e.status_code,
            detail=create_error_response(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error generating Excel: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={"error": True, "message": f"Internal server error: {str(e)}"}
        )
