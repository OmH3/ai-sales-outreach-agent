"""Lead scoring service"""

from typing import Dict, Any, Optional
from app.models.lead import LeadInput
from app.models.analysis import LeadScore
from app.services.llm_service import LLMService
from app.core.prompts import PromptTemplates
from app.core.constants import SCORING_WEIGHTS, LeadRole, CompanySize
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ScoringService:
    """Service for scoring lead quality"""
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        """Initialize scoring service
        
        Args:
            llm_service: LLM service instance
        """
        self.llm_service = llm_service or LLMService()
        self.prompts = PromptTemplates()
        self.weights = SCORING_WEIGHTS
        logger.info("ScoringService initialized")
    
    async def score_lead(
        self,
        lead: LeadInput,
        analysis_context: Optional[str] = None,
    ) -> LeadScore:
        """Score lead quality and fit
        
        Args:
            lead: Lead input data
            analysis_context: Optional analysis text for context
            
        Returns:
            Lead scoring result
        """
        try:
            logger.info(f"Scoring lead: {lead.name}")
            
            # Calculate component scores
            role_score = self._score_role_seniority(lead.role)
            size_score = self._score_company_size(lead.company_size)
            industry_score = self._score_industry_fit(lead.industry)
            intent_score = self._score_intent_signals(lead)
            data_score = self._score_data_completeness(lead)
            
            # Calculate overall score
            overall = (
                role_score +
                size_score +
                industry_score +
                intent_score +
                data_score
            )
            
            # Determine quality tier
            quality_tier = self._determine_quality_tier(overall)
            
            # Generate reasoning
            reasoning = self._generate_reasoning(
                overall,
                role_score,
                size_score,
                industry_score,
                intent_score,
                data_score,
                lead,
            )
            
            # Extract strengths and weaknesses
            strengths, weaknesses = self._analyze_strengths_weaknesses(
                role_score,
                size_score,
                industry_score,
                intent_score,
                data_score,
                lead,
            )
            
            # Determine priority and action
            priority = self._determine_priority(overall, quality_tier)
            action = self._recommend_action(overall, quality_tier, lead)
            
            lead_score = LeadScore(
                overall_score=round(overall, 1),
                quality_tier=quality_tier,
                role_seniority_score=round(role_score, 2),
                company_size_score=round(size_score, 2),
                industry_fit_score=round(industry_score, 2),
                intent_signals_score=round(intent_score, 2),
                data_completeness_score=round(data_score, 2),
                reasoning=reasoning,
                strengths=strengths,
                weaknesses=weaknesses,
                priority_level=priority,
                recommended_action=action,
            )
            
            logger.info(f"Lead scored: {overall:.1f}/10 ({quality_tier})")
            return lead_score
            
        except Exception as e:
            logger.error(f"Error scoring lead: {e}", exc_info=True)
            raise
    
    def _score_role_seniority(self, role: str) -> float:
        """Score based on role seniority (0-2.5 points)
        
        Args:
            role: Job title
            
        Returns:
            Score (0-2.5)
        """
        role_lower = role.lower()
        
        # C-Level (2.3-2.5)
        if any(title in role_lower for title in ["ceo", "cto", "cfo", "coo", "cmo"]):
            return 2.5
        
        # Founder (2.3-2.5)
        if "founder" in role_lower or "owner" in role_lower:
            return 2.4
        
        # VP Level (1.8-2.2)
        if "vp" in role_lower or "vice president" in role_lower:
            return 2.0
        
        # Head/Director (1.5-1.8)
        if "head of" in role_lower or "director" in role_lower:
            return 1.7
        
        # Manager (1.0-1.5)
        if "manager" in role_lower:
            return 1.2
        
        # Individual contributor (0.5-1.0)
        return 0.8
    
    def _score_company_size(self, company_size: Optional[str]) -> float:
        """Score based on company size (0-2 points)
        
        Args:
            company_size: Company size string
            
        Returns:
            Score (0-2)
        """
        if not company_size:
            return 1.0  # Unknown
        
        size_lower = company_size.lower()
        
        # Extract number if present
        import re
        numbers = re.findall(r'\d+', size_lower)
        
        if numbers:
            size_num = int(numbers[0])
            
            # Sweet spot: 50-500 employees (1.8-2.0)
            if 50 <= size_num <= 500:
                return 2.0
            
            # Small but viable: 20-49 (1.5-1.8)
            elif 20 <= size_num < 50:
                return 1.7
            
            # Large enterprise: 500+ (1.5-1.7)
            elif size_num > 500:
                return 1.6
            
            # Very small: < 20 (1.0-1.4)
            else:
                return 1.2
        
        # Based on keywords
        if "enterprise" in size_lower or "1000+" in size_lower:
            return 1.6
        elif "medium" in size_lower or "200" in size_lower:
            return 1.9
        elif "small" in size_lower or "50" in size_lower:
            return 1.7
        elif "startup" in size_lower or "10" in size_lower:
            return 1.2
        
        return 1.0
    
    def _score_industry_fit(self, industry: str) -> float:
        """Score based on industry fit (0-2 points)
        
        Args:
            industry: Industry category
            
        Returns:
            Score (0-2)
        """
        industry_lower = industry.lower()
        
        # High-fit industries (1.8-2.0)
        high_fit = ["b2b saas", "saas", "software", "fintech", "martech"]
        if any(ind in industry_lower for ind in high_fit):
            return 2.0
        
        # Medium-fit industries (1.4-1.7)
        medium_fit = ["tech", "ecommerce", "healthcare", "education"]
        if any(ind in industry_lower for ind in medium_fit):
            return 1.6
        
        # Lower-fit industries (1.0-1.3)
        return 1.2
    
    def _score_intent_signals(self, lead: LeadInput) -> float:
        """Score based on intent signals (0-2 points)
        
        Args:
            lead: Lead input
            
        Returns:
            Score (0-2)
        """
        score = 0.5  # Base score
        
        text_to_check = f"{lead.bio or ''} {lead.additional_context or ''}".lower()
        
        # High intent signals (+0.5 each, max 2.0)
        if any(word in text_to_check for word in ["funding", "raised", "series"]):
            score += 0.5
        
        if any(word in text_to_check for word in ["hiring", "scaling", "growing"]):
            score += 0.4
        
        if any(word in text_to_check for word in ["need", "looking for", "seeking"]):
            score += 0.3
        
        if any(word in text_to_check for word in ["urgent", "asap", "immediately"]):
            score += 0.3
        
        return min(score, 2.0)
    
    def _score_data_completeness(self, lead: LeadInput) -> float:
        """Score based on data completeness (0-1.5 points)
        
        Args:
            lead: Lead input
            
        Returns:
            Score (0-1.5)
        """
        score = 0.5  # Base for required fields
        
        if lead.company_size:
            score += 0.2
        
        if lead.bio and len(lead.bio) > 20:
            score += 0.3
        
        if lead.additional_context:
            score += 0.2
        
        if lead.linkedin_url:
            score += 0.15
        
        if lead.company_website:
            score += 0.15
        
        return min(score, 1.5)
    
    def _determine_quality_tier(self, overall_score: float) -> str:
        """Determine quality tier from score
        
        Args:
            overall_score: Overall score
            
        Returns:
            Quality tier string
        """
        if overall_score >= 7.5:
            return "High"
        elif overall_score >= 5.0:
            return "Medium"
        else:
            return "Low"
    
    def _generate_reasoning(
        self,
        overall: float,
        role: float,
        size: float,
        industry: float,
        intent: float,
        data: float,
        lead: LeadInput,
    ) -> str:
        """Generate human-readable reasoning
        
        Returns:
            Reasoning string
        """
        parts = []
        
        parts.append(f"Overall score of {overall:.1f}/10 based on:")
        
        if role >= 2.0:
            parts.append(f"• Strong decision-maker role ({lead.role})")
        elif role >= 1.5:
            parts.append(f"• Mid-level decision authority ({lead.role})")
        else:
            parts.append(f"• Limited decision authority ({lead.role})")
        
        if size >= 1.8:
            parts.append(f"• Ideal company size for engagement")
        elif size >= 1.5:
            parts.append(f"• Viable company size")
        
        if industry >= 1.8:
            parts.append(f"• Excellent industry fit ({lead.industry})")
        elif industry >= 1.4:
            parts.append(f"• Good industry alignment ({lead.industry})")
        
        if intent >= 1.5:
            parts.append(f"• Strong buying intent signals detected")
        elif intent >= 1.0:
            parts.append(f"• Moderate intent signals present")
        
        return "\n".join(parts)
    
    def _analyze_strengths_weaknesses(
        self,
        role: float,
        size: float,
        industry: float,
        intent: float,
        data: float,
        lead: LeadInput,
    ) -> tuple[list[str], list[str]]:
        """Analyze strengths and weaknesses
        
        Returns:
            (strengths, weaknesses)
        """
        strengths = []
        weaknesses = []
        
        # Role
        if role >= 2.0:
            strengths.append(f"Senior decision maker ({lead.role})")
        elif role < 1.5:
            weaknesses.append(f"Limited decision authority")
        
        # Size
        if size >= 1.8:
            strengths.append("Ideal company size for deal potential")
        elif size < 1.3:
            weaknesses.append("Small company size may limit budget")
        
        # Industry
        if industry >= 1.8:
            strengths.append(f"Perfect industry fit ({lead.industry})")
        elif industry < 1.4:
            weaknesses.append("Industry fit could be stronger")
        
        # Intent
        if intent >= 1.5:
            strengths.append("Strong buying signals present")
        elif intent < 1.0:
            weaknesses.append("Limited intent signals detected")
        
        # Data
        if data < 1.0:
            weaknesses.append("Incomplete lead data")
        
        return strengths, weaknesses
    
    def _determine_priority(self, score: float, tier: str) -> str:
        """Determine priority level
        
        Returns:
            Priority string
        """
        if score >= 8.0:
            return "Very High"
        elif score >= 7.0:
            return "High"
        elif score >= 5.0:
            return "Medium"
        else:
            return "Low"
    
    def _recommend_action(self, score: float, tier: str, lead: LeadInput) -> str:
        """Recommend next action
        
        Returns:
            Action recommendation
        """
        if score >= 8.0:
            return "Immediate personalized outreach - high priority"
        elif score >= 7.0:
            return "Prioritize for outreach within 24 hours"
        elif score >= 5.5:
            return "Include in regular outreach cadence"
        elif score >= 4.0:
            return "Nurture campaign - longer-term opportunity"
        else:
            return "Low priority - consider for future campaigns"