"""JIRA API client."""
import base64
import httpx
import certifi
from typing import Dict, Any, Optional, List
from app.core.config import get_settings
from app.core.errors import JIRAException
from app.core.logging import get_logger
from app.jira.models import JIRACredentials, JIRATicket


logger = get_logger(__name__)
settings = get_settings()


class JIRAClient:
    """Client for interacting with JIRA API."""
    
    def __init__(self, credentials: JIRACredentials):
        """Initialize JIRA client with credentials."""
        self.credentials = credentials
        self.base_url = settings.jira_base_url
        self._setup_auth()
    
    def _setup_auth(self):
        """Setup authentication headers."""
        # Create Basic Auth token
        auth_string = f"{self.credentials.jira_email}:{self.credentials.jira_api_token}"
        auth_bytes = auth_string.encode("ascii")
        auth_b64 = base64.b64encode(auth_bytes).decode("ascii")
        
        self.headers = {
            "Authorization": f"Basic {auth_b64}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
    
    async def fetch_ticket(self) -> JIRATicket:
        """Fetch JIRA ticket details."""
        try:
            # Construct URL with fields
            fields_param = ",".join(self.credentials.fields) if self.credentials.fields else ""
            url = f"{self.base_url}/rest/api/3/issue/{self.credentials.ticket_id}"
            
            if fields_param:
                url = f"{url}?fields={fields_param}"
            
            logger.info(f"Fetching JIRA ticket: {self.credentials.ticket_id}")
            
            # Use SSL verification based on config (disable for corporate networks with SSL inspection)
            ssl_verify = settings.ssl_verify if settings.ssl_verify else False
            async with httpx.AsyncClient(timeout=30.0, verify=ssl_verify) as client:
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 404:
                    raise JIRAException(f"Ticket {self.credentials.ticket_id} not found")
                elif response.status_code == 401:
                    raise JIRAException("Invalid JIRA credentials")
                elif response.status_code != 200:
                    raise JIRAException(
                        f"Failed to fetch ticket: {response.status_code}",
                        details={"status": response.status_code, "text": response.text}
                    )
                
                data = response.json()
                
                # Extract and normalize data
                fields = data.get("fields", {})
                
                # Extract summary
                summary = fields.get("summary", "")
                
                # Extract description - handle different formats
                description = self._extract_text(fields.get("description", ""))
                
                # Extract acceptance criteria from custom field
                acceptance_criteria = ""
                if "customfield_12203" in fields:
                    acceptance_criteria = self._extract_text(fields.get("customfield_12203", ""))
                
                return JIRATicket(
                    ticket_id=self.credentials.ticket_id,
                    summary=summary,
                    description=description,
                    acceptance_criteria=acceptance_criteria,
                    raw=data
                )
                
        except httpx.TimeoutException:
            raise JIRAException("Request timed out")
        except httpx.RequestError as e:
            raise JIRAException(f"Network error: {str(e)}")
        except Exception as e:
            if isinstance(e, JIRAException):
                raise
            raise JIRAException(f"Unexpected error: {str(e)}")
    
    def _extract_text(self, field_value: Any) -> str:
        """Extract plain text from JIRA field value."""
        if not field_value:
            return ""
        
        # Handle string
        if isinstance(field_value, str):
            return field_value
        
        # Handle Atlassian Document Format (ADF)
        if isinstance(field_value, dict):
            if "content" in field_value:
                return self._extract_adf_text(field_value)
            return str(field_value)
        
        return str(field_value)
    
    def _extract_adf_text(self, adf_doc: Dict[str, Any]) -> str:
        """Extract text from Atlassian Document Format."""
        texts = []
        
        def extract_content(node: Dict[str, Any]):
            """Recursively extract text from ADF nodes."""
            if node.get("type") == "text":
                texts.append(node.get("text", ""))
            
            if "content" in node:
                for child in node["content"]:
                    extract_content(child)
        
        extract_content(adf_doc)
        return "\n".join(texts)
