from openai import AzureOpenAI, OpenAI
from langchain_openai import AzureChatOpenAI, ChatOpenAI
from app.config import settings
from typing import Optional, Union
import logging

logger = logging.getLogger(__name__)


class LLMClient:
    """Unified OpenAI client wrapper supporting both Azure and Standard OpenAI."""
    
    def __init__(self):
        self._client: Optional[Union[AzureOpenAI, OpenAI]] = None
        self._langchain_client: Optional[Union[AzureChatOpenAI, ChatOpenAI]] = None
        self.use_standard_openai = bool(settings.openai_api_key)
        
        if self.use_standard_openai:
            logger.info("Configured to use STANDARD OpenAI")
        else:
            logger.info("Configured to use AZURE OpenAI")
    
    @property
    def client(self) -> Union[AzureOpenAI, OpenAI]:
        """Get or create OpenAI client instance."""
        if self._client is None:
            if self.use_standard_openai:
                self._client = OpenAI(
                    api_key=settings.openai_api_key
                )
                logger.info("Standard OpenAI client initialized")
            else:
                self._client = AzureOpenAI(
                    api_key=settings.azure_openai_api_key,
                    api_version=settings.azure_openai_api_version,
                    azure_endpoint=settings.azure_openai_endpoint
                )
                logger.info("Azure OpenAI client initialized")
        return self._client
    
    @property
    def langchain_client(self) -> Union[AzureChatOpenAI, ChatOpenAI]:
        """Get or create LangChain OpenAI client."""
        if self._langchain_client is None:
            if self.use_standard_openai:
                self._langchain_client = ChatOpenAI(
                    api_key=settings.openai_api_key,
                    model=settings.openai_model,
                    max_completion_tokens=2000
                )
                logger.info("LangChain Standard OpenAI client initialized")
            else:
                self._langchain_client = AzureChatOpenAI(
                    azure_endpoint=settings.azure_openai_endpoint,
                    api_key=settings.azure_openai_api_key,
                    api_version=settings.azure_openai_api_version,
                    azure_deployment=settings.azure_openai_deployment,
                    max_completion_tokens=2000
                )
                logger.info("LangChain Azure OpenAI client initialized")
        return self._langchain_client
    
    def chat_completion(self, messages: list, max_completion_tokens: int = 2000) -> str:
        """
        Generate chat completion using configured provider.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            max_completion_tokens: Maximum tokens in response
            
        Returns:
            Generated text response
        """
        try:
            if self.use_standard_openai:
                response = self.client.chat.completions.create(
                    model=settings.openai_model,
                    messages=messages,
                    max_completion_tokens=max_completion_tokens
                )
            else:
                response = self.client.chat.completions.create(
                    model=settings.azure_openai_deployment,
                    messages=messages,
                    max_completion_tokens=max_completion_tokens
                )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Chat completion error: {e}")
            raise


# Global LLM client instance
llm_client = LLMClient()
