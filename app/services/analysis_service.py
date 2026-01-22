"""Lead analysis service"""

from typing import Dict, Any, List, Optional
from app.models.lead import LeadInput, LeadAnalysis
from app.models.analysis import PainPoint, AnalysisResult
from app.services.llm_service import LLMService
from app.core.prompts import PromptTemplates
from app.core.constants import INDUSTRY_PAIN_POINTS, ROLE_PRIORITIES
from app.utils.logger import get_logger
import uuid
from datetime import datetime

logger = get_logger(__name__)


class AnalysisService:
    """Service for analyzing leads and extracting insights"""
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        """Initialize analysis service
        
        Args:
            llm_service: LLM service instance (creates new if not provided)
        """
        self.llm_service = llm_service or LLMService()
        self.prompts = PromptTemplates()
        logger.info("AnalysisService initialized")
    
    async def analyze_lead(self, lead: LeadInput) -> LeadAnalysis:
        """Perform comprehensive lead analysis
        
        Args:
            lead: Lead input data
            
        Returns:
            Complete lead analysis
        """
        try:
            start_time = datetime.utcnow()
            logger.info(f"Analyzing lead: {lead.name} at {lead.company}")
            
            # Format the analysis prompt
            user_prompt = self.prompts.format_prompt(
                self.prompts.LEAD_ANALYZER_PROMPT,
                name=lead.name,
                role=lead.role,
                company=lead.company,
                industry=lead.industry,
                company_size=lead.company_size or "Unknown",
                bio=lead.bio or "Not provided",
                additional_info=lead.additional_context or "None",
            )
            
            # Generate analysis
            analysis_text = await self.llm_service.generate_completion(
                system_prompt=self.prompts.LEAD_ANALYZER_SYSTEM,
                user_prompt=user_prompt,
                temperature=0.7,
            )
            
            # Extract structured insights
            pain_points = await self._extract_pain_points(lead, analysis_text)
            intent_signals = await self._extract_intent_signals(lead, analysis_text)
            personalization_hooks = await self._extract_hooks(lead, analysis_text)
            business_context = await self._extract_context(lead, analysis_text)
            
            # Import scoring service here to avoid circular import
            from app.services.scoring_service import ScoringService
            scoring_service = ScoringService(self.llm_service)
            lead_score_obj = await scoring_service.score_lead(lead, analysis_text)
            
            # Create analysis result
            lead_id = f"lead_{uuid.uuid4().hex[:12]}"
            analysis = LeadAnalysis(
                lead_id=lead_id,
                lead_input=lead,
                pain_points=pain_points,
                intent_signals=intent_signals,
                business_context=business_context,
                personalization_hooks=personalization_hooks,
                lead_score=lead_score_obj.overall_score,
                score_breakdown={
                    "role_seniority": lead_score_obj.role_seniority_score,
                    "company_size": lead_score_obj.company_size_score,
                    "industry_fit": lead_score_obj.industry_fit_score,
                    "intent_signals": lead_score_obj.intent_signals_score,
                    "data_completeness": lead_score_obj.data_completeness_score,
                },
                quality_tier=lead_score_obj.quality_tier,
            )
            
            elapsed = (datetime.utcnow() - start_time).total_seconds()
            logger.info(f"Lead analysis completed in {elapsed:.2f}s - Score: {analysis.lead_score}/10")
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing lead: {e}", exc_info=True)
            raise
    
    async def _extract_pain_points(
        self,
        lead: LeadInput,
        analysis_text: str,
    ) -> List[str]:
        """Extract pain points from analysis
        
        Args:
            lead: Lead input
            analysis_text: Raw analysis text
            
        Returns:
            List of pain points
        """
        try:
            # Get industry-specific pain points as context
            industry_hints = INDUSTRY_PAIN_POINTS.get(
                lead.industry,
                INDUSTRY_PAIN_POINTS.get("Other", [])
            )
            
            prompt = self.prompts.format_prompt(
                self.prompts.PAIN_POINT_EXTRACTOR_PROMPT,
                role=lead.role,
                industry=lead.industry,
                company_size=lead.company_size or "Unknown",
                context=f"{analysis_text}\n\nIndustry context: {', '.join(industry_hints[:3])}",
            )
            
            response = await self.llm_service.generate_completion(
                system_prompt="You are a B2B pain point expert. Extract specific, actionable pain points.",
                user_prompt=f"{prompt}\n\nProvide exactly 3-5 pain points, one per line, starting with '-'.",
                temperature=0.6,
            )
            
            # Parse pain points from response
            pain_points = []
            for line in response.split("\n"):
                line = line.strip()
                if line.startswith("-") or line.startswith("•") or line.startswith("*"):
                    pain_point = line[1:].strip()
                    if pain_point and len(pain_point) > 10:
                        pain_points.append(pain_point)
            
            # Fallback to industry defaults if extraction failed
            if len(pain_points) < 2:
                pain_points = industry_hints[:3]
            
            return pain_points[:5]  # Max 5
            
        except Exception as e:
            logger.error(f"Error extracting pain points: {e}")
            # Return defaults
            return INDUSTRY_PAIN_POINTS.get(lead.industry, [])[:3]
    
    async def _extract_intent_signals(
        self,
        lead: LeadInput,
        analysis_text: str,
    ) -> List[str]:
        """Extract buying intent signals
        
        Args:
            lead: Lead input
            analysis_text: Raw analysis text
            
        Returns:
            List of intent signals
        """
        try:
            signals = []
            
            # Check for explicit signals in bio/context
            text_to_check = f"{lead.bio or ''} {lead.additional_context or ''}".lower()
            
            intent_keywords = {
                "funding": ["raised", "funding", "series a", "series b", "invested"],
                "hiring": ["hiring", "growing team", "expanding", "recruiting"],
                "growth": ["scaling", "growth", "rapid", "fast-growing"],
                "pain": ["struggling", "challenge", "problem", "issue", "need"],
                "timing": ["now", "urgent", "immediately", "asap", "priority"],
            }
            
            for signal_type, keywords in intent_keywords.items():
                for keyword in keywords:
                    if keyword in text_to_check:
                        if signal_type == "funding":
                            signals.append(f"Recent funding round (growth mode)")
                        elif signal_type == "hiring":
                            signals.append(f"Hiring/expanding team (scaling indicator)")
                        elif signal_type == "growth":
                            signals.append(f"Fast growth phase (likely needs tools)")
                        elif signal_type == "pain":
                            signals.append(f"Explicit pain point mentioned")
                        elif signal_type == "timing":
                            signals.append(f"Time-sensitive need indicated")
                        break
            
            # Check role seniority
            senior_roles = ["ceo", "cto", "vp", "head of", "director", "founder"]
            if any(role in lead.role.lower() for role in senior_roles):
                signals.append(f"Senior decision maker ({lead.role})")
            
            # Remove duplicates
            signals = list(dict.fromkeys(signals))
            
            return signals[:5]  # Max 5
            
        except Exception as e:
            logger.error(f"Error extracting intent signals: {e}")
            return []
    
    async def _extract_hooks(
        self,
        lead: LeadInput,
        analysis_text: str,
    ) -> List[str]:
        """Extract personalization hooks
        
        Args:
            lead: Lead input
            analysis_text: Raw analysis text
            
        Returns:
            List of personalization hooks
        """
        try:
            hooks = []
            
            # Company name
            hooks.append(f"Works at {lead.company}")
            
            # Role-specific
            hooks.append(f"{lead.role} role")
            
            # Industry
            hooks.append(f"{lead.industry} industry expertise")
            
            # Check for unique elements in bio
            if lead.bio:
                if "previously" in lead.bio.lower() or "former" in lead.bio.lower():
                    hooks.append("Previous experience mentioned in bio")
            
            # Check additional context
            if lead.additional_context:
                hooks.append(f"Context: {lead.additional_context[:50]}...")
            
            return hooks[:4]  # Max 4
            
        except Exception as e:
            logger.error(f"Error extracting hooks: {e}")
            return [f"Works at {lead.company}"]
    
    async def _extract_context(
        self,
        lead: LeadInput,
        analysis_text: str,
    ) -> str:
        """Extract business context summary
        
        Args:
            lead: Lead input
            analysis_text: Raw analysis text
            
        Returns:
            Business context string
        """
        try:
            # Simple context based on available data
            context_parts = []
            
            # Industry + stage
            if lead.company_size:
                if "1-10" in lead.company_size or "startup" in lead.company_size.lower():
                    context_parts.append(f"Early-stage {lead.industry} startup")
                elif "50" in lead.company_size or "small" in lead.company_size.lower():
                    context_parts.append(f"Growing {lead.industry} company")
                else:
                    context_parts.append(f"Established {lead.industry} company")
            else:
                context_parts.append(f"{lead.industry} company")
            
            # Role implication
            if "head" in lead.role.lower() or "vp" in lead.role.lower():
                context_parts.append("with senior leadership")
            
            # Additional context
            if lead.additional_context:
                context_parts.append(f"({lead.additional_context[:100]})")
            
            return " ".join(context_parts)
            
        except Exception as e:
            logger.error(f"Error extracting context: {e}")
            return f"{lead.industry} company with {lead.role}"