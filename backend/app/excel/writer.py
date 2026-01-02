"""Excel file writer for test cases."""
import io
import os
from typing import List, Optional
from pathlib import Path
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Alignment, PatternFill, Font, Border, Side
from openpyxl.utils import get_column_letter
from app.core.errors import ExcelException
from app.core.logging import get_logger
from app.excel.mapping import ExcelMapping
from app.llm.schemas import TestCase


logger = get_logger(__name__)


class ExcelWriter:
    """Writer for Excel test case files."""
    
    def __init__(self, template_path: Optional[str] = None):
        """Initialize Excel writer."""
        self.template_path = template_path or self._get_default_template_path()
        self.mapping = ExcelMapping()
    
    def _get_default_template_path(self) -> str:
        """Get default template path."""
        # Go up from backend/app/excel to root, then to templates
        current_dir = Path(__file__).parent.parent.parent.parent
        template_path = current_dir / "templates" / "testcase_template.xlsx"
        return str(template_path)
    
    async def generate_excel(
        self,
        testcases: List[TestCase],
        template_name: Optional[str] = None
    ) -> bytes:
        """Generate Excel file from test cases."""
        try:
            # Use specified template or default
            if template_name:
                template_path = Path(self.template_path).parent / template_name
            else:
                template_path = Path(self.template_path)
            
            # Load workbook from template or create new
            if template_path.exists():
                logger.info(f"Loading template from: {template_path}")
                workbook = load_workbook(str(template_path))
                worksheet = workbook.active
            else:
                logger.info("Template not found, creating new workbook")
                workbook, worksheet = self._create_new_workbook()
            
            # Get starting row (after headers)
            start_row = ExcelMapping.DATA_START_ROW
            
            # Find the actual last row with data in template
            existing_rows = worksheet.max_row
            if existing_rows > 1:
                start_row = existing_rows + 1
            
            # Add test cases
            for idx, testcase in enumerate(testcases):
                row_num = start_row + idx
                row_data = ExcelMapping.prepare_row_data(testcase)
                
                for column, value in row_data.items():
                    cell = worksheet[f"{column}{row_num}"]
                    cell.value = value
                    
                    # Apply text wrapping and alignment
                    cell.alignment = Alignment(
                        wrap_text=True,
                        vertical="top",
                        horizontal="left"
                    )
                    
                    # Copy style from first data row if it exists
                    if existing_rows > 1:
                        template_cell = worksheet[f"{column}2"]
                        if template_cell.font:
                            cell.font = Font(
                                name=template_cell.font.name,
                                size=template_cell.font.size,
                                bold=template_cell.font.bold,
                                italic=template_cell.font.italic,
                                color=template_cell.font.color
                            )
                        if template_cell.border:
                            cell.border = template_cell.border
                        if template_cell.fill:
                            cell.fill = template_cell.fill
            
            # Adjust column widths
            for column, width in ExcelMapping.get_column_widths().items():
                worksheet.column_dimensions[column].width = width
            
            # Auto-adjust row heights (simple approach)
            for row in range(start_row, start_row + len(testcases)):
                worksheet.row_dimensions[row].height = 60
            
            # Save to bytes
            output = io.BytesIO()
            workbook.save(output)
            output.seek(0)
            
            logger.info(f"Generated Excel with {len(testcases)} test cases")
            return output.read()
            
        except Exception as e:
            logger.error(f"Excel generation failed: {str(e)}")
            raise ExcelException(f"Failed to generate Excel: {str(e)}")
    
    def _create_new_workbook(self) -> tuple:
        """Create a new workbook with headers."""
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "Test Cases"
        
        # Add headers
        for column, header in ExcelMapping.COLUMN_HEADERS.items():
            cell = worksheet[f"{column}1"]
            cell.value = header
            cell.font = Font(bold=True, size=11)
            cell.fill = PatternFill(start_color="E0E0E0", end_color="E0E0E0", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
            
            # Add border
            border = Border(
                left=Side(style="thin"),
                right=Side(style="thin"),
                top=Side(style="thin"),
                bottom=Side(style="thin")
            )
            cell.border = border
        
        # Set column widths
        for column, width in ExcelMapping.get_column_widths().items():
            worksheet.column_dimensions[column].width = width
        
        return workbook, worksheet
