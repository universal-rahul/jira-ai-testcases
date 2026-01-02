"""JIRA API routes."""
from fastapi import APIRouter, HTTPException
from app.jira.models import JIRACredentials, JIRATicket
from app.jira.client import JIRAClient
from app.core.errors import JIRAException, create_error_response
from app.core.logging import get_logger


logger = get_logger(__name__)
router = APIRouter(prefix="/api/jira", tags=["JIRA"])


@router.post("/fetch", response_model=JIRATicket)
async def fetch_jira_ticket(credentials: JIRACredentials):
    """Fetch JIRA ticket details."""
    try:
        logger.info(f"Fetching JIRA ticket: {credentials.ticket_id}")
        
        # Create JIRA client with credentials (not persisted)
        client = JIRAClient(credentials)
        
        # Fetch ticket
        ticket = await client.fetch_ticket()
        
        return ticket
        
    except JIRAException as e:
        logger.error(f"JIRA error: {e.message}")
        raise HTTPException(
            status_code=e.status_code,
            detail=create_error_response(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching JIRA ticket: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={"error": True, "message": f"Internal server error: {str(e)}"}
        )
