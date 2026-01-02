"""OpenAI LLM client for test case generation."""
import json
import httpx
import certifi
from typing import Dict, Any, List, Optional
from app.core.config import get_settings
from app.core.errors import LLMException
from app.core.logging import get_logger


logger = get_logger(__name__)
settings = get_settings()


class LLMClient:
    """Client for OpenAI-compatible LLM API."""
    
    def __init__(self):
        """Initialize LLM client."""
        self.api_key = settings.openai_api_key
        self.base_url = settings.openai_base_url
        self.model = settings.openai_model
        
        if not self.api_key:
            raise LLMException("OpenAI API key not configured")
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def generate_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 4000
    ) -> str:
        """Generate completion from LLM."""
        try:
            url = f"{self.base_url}/chat/completions"
            
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": temperature,
                "max_tokens": max_tokens,
                "response_format": {"type": "json_object"}  # Force JSON response
            }
            
            logger.info(f"Sending request to LLM model: {self.model}")
            
            # Use SSL verification based on config (disable for corporate networks with SSL inspection)
            ssl_verify = settings.ssl_verify if settings.ssl_verify else False
            async with httpx.AsyncClient(timeout=60.0, verify=ssl_verify) as client:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json=payload
                )
                
                if response.status_code != 200:
                    error_msg = f"LLM API error: {response.status_code}"
                    logger.error(f"{error_msg} - {response.text}")
                    raise LLMException(error_msg)
                
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                
                return content
                
        except httpx.TimeoutException:
            raise LLMException("LLM request timed out")
        except httpx.RequestError as e:
            raise LLMException(f"Network error: {str(e)}")
        except Exception as e:
            if isinstance(e, LLMException):
                raise
            logger.error(f"Unexpected LLM error: {str(e)}")
            raise LLMException(f"Unexpected error: {str(e)}")
    
    async def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        max_retries: int = 3
    ) -> Any:
        """Generate JSON response with retry logic."""
        for attempt in range(max_retries):
            try:
                response = await self.generate_completion(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt
                )
                
                # Try to parse JSON
                try:
                    return json.loads(response)
                except json.JSONDecodeError:
                    logger.warning(f"Invalid JSON on attempt {attempt + 1}, trying to repair")
                    
                    # Try to repair JSON
                    from app.llm.json_repair import JSONRepair
                    repaired = JSONRepair.repair_json(response)
                    
                    if repaired:
                        return repaired
                    
                    # If repair failed and we have retries left, try again
                    if attempt < max_retries - 1:
                        continue
                    
                    raise LLMException("Failed to generate valid JSON after repairs")
                    
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
        
        raise LLMException(f"Failed after {max_retries} attempts")
