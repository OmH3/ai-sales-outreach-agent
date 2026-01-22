"""LLM interaction service using Groq"""

from typing import Optional, Dict, Any, List
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
import asyncio
from app.core.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class LLMService:
    """Service for interacting with Groq LLM"""
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ):
        """Initialize LLM service
        
        Args:
            model_name: Model to use (defaults to config)
            temperature: Sampling temperature (defaults to config)
            max_tokens: Maximum tokens in response (defaults to config)
        """
        self.model_name = model_name or settings.model_name
        self.temperature = temperature or settings.temperature
        self.max_tokens = max_tokens or settings.max_tokens
        
        self._llm = None
        logger.info(f"LLMService initialized with model: {self.model_name}")
    
    @property
    def llm(self) -> ChatGroq:
        """Lazy load LLM instance"""
        if self._llm is None:
            self._llm = ChatGroq(
                api_key=settings.groq_api_key,
                model=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
        return self._llm
    
    async def generate_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
    ) -> str:
        """Generate a text completion
        
        Args:
            system_prompt: System instruction
            user_prompt: User message
            temperature: Override default temperature
            
        Returns:
            Generated text
        """
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
            
            # Override temperature if provided
            llm = self.llm
            if temperature is not None:
                llm = ChatGroq(
                    api_key=settings.groq_api_key,
                    model=self.model_name,
                    temperature=temperature,
                    max_tokens=self.max_tokens,
                )
            
            # Generate response
            response = await llm.ainvoke(messages)
            
            logger.debug(f"Generated completion: {len(response.content)} chars")
            return response.content
            
        except Exception as e:
            logger.error(f"Error generating completion: {e}")
            raise
    
    async def generate_structured_output(
        self,
        system_prompt: str,
        user_prompt: str,
        output_schema: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate structured JSON output
        
        Args:
            system_prompt: System instruction
            user_prompt: User message  
            output_schema: Expected JSON schema
            
        Returns:
            Parsed JSON response
        """
        try:
            # Add JSON formatting instruction
            enhanced_system = f"{system_prompt}\n\nYou must respond with valid JSON only."
            
            messages = [
                SystemMessage(content=enhanced_system),
                HumanMessage(content=user_prompt),
            ]
            
            response = await self.llm.ainvoke(messages)
            
            # Parse JSON
            parser = JsonOutputParser()
            try:
                parsed = parser.parse(response.content)
                logger.debug(f"Parsed structured output: {list(parsed.keys())}")
                return parsed
            except Exception as parse_error:
                # Fallback: try to extract JSON from markdown code blocks
                content = response.content.strip()
                if "```json" in content:
                    json_str = content.split("```json")[1].split("```")[0].strip()
                    import json
                    parsed = json.loads(json_str)
                    return parsed
                else:
                    logger.error(f"Failed to parse JSON: {parse_error}")
                    raise
                    
        except Exception as e:
            logger.error(f"Error generating structured output: {e}")
            raise
    
    async def generate_with_template(
        self,
        template: ChatPromptTemplate,
        variables: Dict[str, Any],
    ) -> str:
        """Generate completion using a prompt template
        
        Args:
            template: ChatPromptTemplate
            variables: Variables to inject into template
            
        Returns:
            Generated text
        """
        try:
            chain = template | self.llm | StrOutputParser()
            result = await chain.ainvoke(variables)
            
            logger.debug(f"Generated with template: {len(result)} chars")
            return result
            
        except Exception as e:
            logger.error(f"Error with template generation: {e}")
            raise
    
    async def batch_generate(
        self,
        prompts: List[tuple[str, str]],
        temperature: Optional[float] = None,
    ) -> List[str]:
        """Generate multiple completions in parallel
        
        Args:
            prompts: List of (system_prompt, user_prompt) tuples
            temperature: Override temperature
            
        Returns:
            List of generated texts
        """
        try:
            tasks = [
                self.generate_completion(system, user, temperature)
                for system, user in prompts
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Handle any errors
            outputs = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"Batch generation error for prompt {i}: {result}")
                    outputs.append("")
                else:
                    outputs.append(result)
            
            return outputs
            
        except Exception as e:
            logger.error(f"Error in batch generation: {e}")
            raise
    
    def create_chain(
        self,
        system_prompt: str,
        output_parser: Optional[Any] = None,
    ):
        """Create a reusable LangChain chain
        
        Args:
            system_prompt: System instruction
            output_parser: Optional output parser
            
        Returns:
            Configured chain
        """
        template = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}"),
        ])
        
        parser = output_parser or StrOutputParser()
        chain = template | self.llm | parser
        
        return chain
    
    async def stream_completion(
        self,
        system_prompt: str,
        user_prompt: str,
    ):
        """Stream completion tokens (generator)
        
        Args:
            system_prompt: System instruction
            user_prompt: User message
            
        Yields:
            Token chunks
        """
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
            
            async for chunk in self.llm.astream(messages):
                if chunk.content:
                    yield chunk.content
                    
        except Exception as e:
            logger.error(f"Error streaming completion: {e}")
            raise
    
    def get_token_count(self, text: str) -> int:
        """Estimate token count for text
        
        Args:
            text: Input text
            
        Returns:
            Estimated token count
        """
        # Rough estimation: ~4 characters per token
        return len(text) // 4
    
    async def validate_response_quality(
        self,
        response: str,
        min_length: int = 50,
        max_length: int = 5000,
    ) -> tuple[bool, str]:
        """Validate LLM response quality
        
        Args:
            response: Generated response
            min_length: Minimum acceptable length
            max_length: Maximum acceptable length
            
        Returns:
            (is_valid, reason)
        """
        if not response or not response.strip():
            return False, "Empty response"
        
        if len(response) < min_length:
            return False, f"Response too short ({len(response)} chars)"
        
        if len(response) > max_length:
            return False, f"Response too long ({len(response)} chars)"
        
        # Check for common error patterns
        error_patterns = [
            "I apologize",
            "I cannot",
            "I'm unable to",
            "As an AI",
            "I don't have access",
        ]
        
        for pattern in error_patterns:
            if pattern.lower() in response.lower()[:100]:
                return False, f"Error pattern detected: {pattern}"
        
        return True, "Valid"


# Global instance
llm_service = LLMService()