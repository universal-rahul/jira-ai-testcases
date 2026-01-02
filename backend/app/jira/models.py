"""JIRA data models."""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator


class JIRACredentials(BaseModel):
    """JIRA authentication credentials."""
    ticket_id: str = Field(..., description="JIRA ticket ID (e.g., ORANGE-50065)")
    jira_email: str = Field(..., description="JIRA user email")
    jira_api_token: str = Field(..., description="JIRA API token")
    fields: Optional[List[str]] = Field(
        default=["summary", "description", "customfield_12203"],
        description="Fields to fetch from JIRA"
    )
    
    @validator('ticket_id')
    def validate_ticket_id(cls, v):
        """Validate ticket ID format."""
        if not v or not any(c.isdigit() for c in v):
            raise ValueError("Invalid ticket ID format")
        return v.strip().upper()


class JIRATicket(BaseModel):
    """Normalized JIRA ticket data."""
    ticket_id: str
    summary: str
    description: Optional[str] = ""
    acceptance_criteria: Optional[str] = ""
    raw: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_encoders = {
            dict: lambda v: {k: str(v) if v else "" for k, v in v.items()}
        }
