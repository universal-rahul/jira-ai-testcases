"""OpenAI Responses API client."""
import json
import httpx
from typing import Dict, Any, List, Optional
from app.core.config import get_settings
from app.core.errors import LLMException
from app.core.logging import get_logger


logger = get_logger(__name__)
settings = get_settings()


class OpenAIResponsesClient:
    """Client for OpenAI Responses API."""
    
    def __init__(self):
        self.api_key = settings.openai_api_key
        self.base_url = settings.openai_base_url
        self.model = settings.openai_model
        self.temperature = settings.llm_temperature
        self.max_tokens = settings.llm_max_tokens
        
        if not self.api_key:
            raise LLMException("OpenAI API key is not configured")
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def generate_response(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate a response using OpenAI Responses API."""
        try:
            # Use provided values or defaults from settings
            temp = temperature if temperature is not None else self.temperature
            tokens = max_tokens if max_tokens is not None else self.max_tokens
            
            logger.info(f"Sending request to OpenAI Responses API model: {self.model}")
            
            # Prepare the payload for Responses API
            payload = {
                "model": self.model,
                "input": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_output_tokens": tokens,
                "temperature": temp
            }
            
            # Use SSL verification based on config (disable for corporate networks with SSL inspection)
            ssl_verify = settings.ssl_verify if settings.ssl_verify else False
            async with httpx.AsyncClient(timeout=60.0, verify=ssl_verify) as client:
                response = await client.post(
                    self.base_url,
                    headers=self.headers,
                    json=payload
                )
                
                if response.status_code != 200:
                    error_msg = f"OpenAI API error: {response.status_code}"
                    logger.error(f"{error_msg} - {response.text}")
                    raise LLMException(error_msg)
                
                data = response.json()
                
                # Extract the output text from Responses API
                if not data.get("output"):
                    raise ValueError("Empty response from OpenAI")
                
                output_text = data["output"][0]["content"][0]["text"] if data["output"] else ""
                
                if not output_text:
                    raise ValueError("Empty output text from OpenAI")
                
                return output_text
                
        except httpx.RequestError as e:
            logger.error(f"Network error calling OpenAI: {str(e)}")
            raise LLMException(f"Network error: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error calling OpenAI: {str(e)}")
            raise LLMException(f"AI Generation Error: {str(e)}")
    
    async def generate_json_response(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """Generate a JSON response using OpenAI Responses API."""
        try:
            response_text = await self.generate_response(prompt, temperature, max_tokens)
            
            # Parse JSON response
            try:
                return json.loads(response_text)
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON from OpenAI: {response_text[:200]}...")
                raise LLMException("LLM returned invalid JSON")
                
        except LLMException:
            raise
        except Exception as e:
            logger.error(f"Error generating JSON response: {str(e)}")
            raise LLMException(f"AI Generation Error: {str(e)}")
