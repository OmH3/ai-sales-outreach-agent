"""Personalization engine tool"""

from typing import List, Dict, Any
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from app.utils.logger import get_logger

logger = get_logger(__name__)


class PersonalizationInput(BaseModel):
    """Input schema for personalization"""
    
    name: str = Field(..., description="Lead name")
    role: str = Field(..., description="Role")
    company: str = Field(..., description="Company")
    bio: str = Field("", description="Bio/background")
    context: str = Field("", description="Additional context")


class PersonalizationEngineTool(BaseTool):
    """Tool for generating personalization hooks and angles"""
    
    name: str = "personalization_engine"
    description: str = (
        "Generates personalization hooks and angles for outreach based on lead profile. "
        "Returns specific, actionable personalization elements."
    )
    args_schema: type[BaseModel] = PersonalizationInput
    
    def _run(
        self,
        name: str,
        role: str,
        company: str,
        bio: str = "",
        context: str = "",
    ) -> List[Dict[str, str]]:
        """Generate personalization hooks
        
        Returns:
            List of personalization hooks
        """
        logger.info(f"Generating personalization for {name}")
        
        hooks = []
        
        # Name personalization
        hooks.append({
            "type": "name",
            "hook": f"Use {name.split()[0]} (first name)",
            "usage": f"Hi {name.split()[0]},"
        })
        
        # Role personalization
        hooks.append({
            "type": "role",
            "hook": f"Reference their {role} responsibilities",
            "usage": f"As {role}, you're likely focused on..."
        })
        
        # Company personalization
        hooks.append({
            "type": "company",
            "hook": f"Mention {company} specifically",
            "usage": f"I noticed {company} is..."
        })
        
        # Bio-based personalization
        if bio:
            if "previously" in bio.lower() or "former" in bio.lower():
                hooks.append({
                    "type": "background",
                    "hook": "Reference previous experience",
                    "usage": "Given your background at [previous company]..."
                })
        
        # Context-based personalization
        if context:
            if "funding" in context.lower() or "raised" in context.lower():
                hooks.append({
                    "type": "news",
                    "hook": "Congratulate on funding",
                    "usage": "Congrats on the recent funding round! As you scale..."
                })
            elif "hiring" in context.lower():
                hooks.append({
                    "type": "growth",
                    "hook": "Acknowledge team growth",
                    "usage": "I see you're expanding the team..."
                })
        
        return hooks[:5]
    
    async def _arun(self, *args, **kwargs) -> List[Dict[str, str]]:
        """Async version"""
        return self._run(*args, **kwargs)