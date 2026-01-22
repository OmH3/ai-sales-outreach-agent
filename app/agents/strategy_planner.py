"""Follow-up strategy planner agent"""

from typing import Optional, List
from app.models.lead import LeadInput, LeadAnalysis
from app.models.email import EmailOutput
from app.models.strategy import (
    FollowUpStrategy,
    FollowUpTouchpoint,
    TouchpointChannel,
    TouchpointType,
)
from app.services.llm_service import LLMService
from app.core.prompts import PromptTemplates
from app.core.constants import FOLLOW_UP_TEMPLATES
from app.utils.logger import get_logger
import uuid

logger = get_logger(__name__)


class StrategyPlannerAgent:
    """Agent responsible for planning follow-up strategies"""
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        """Initialize strategy planner agent
        
        Args:
            llm_service: LLM service instance
        """
        self.llm_service = llm_service or LLMService()
        self.prompts = PromptTemplates()
        logger.info("StrategyPlannerAgent initialized")
    
    async def plan(
        self,
        lead: LeadInput,
        analysis: LeadAnalysis,
        initial_email: EmailOutput,
    ) -> FollowUpStrategy:
        """Plan follow-up strategy
        
        Args:
            lead: Lead input data
            analysis: Lead analysis results
            initial_email: Initial email sent
            
        Returns:
            Follow-up strategy
        """
        logger.info(f"Planning follow-up strategy for {lead.name}")
        
        try:
            # Determine cadence type based on lead score
            cadence_type = self._determine_cadence_type(analysis.lead_score)
            
            # Format strategy prompt
            user_prompt = self.prompts.format_prompt(
                self.prompts.STRATEGY_PLANNER_PROMPT,
                name=lead.name,
                role=lead.role,
                company=lead.company,
                industry=lead.industry,
                lead_score=analysis.lead_score,
                initial_email=f"Subject: {initial_email.subject_line}\n\n{initial_email.email_body[:200]}...",
                analysis_context=f"Pain Points: {', '.join(analysis.pain_points[:3])}\n"
                                f"Quality: {analysis.quality_tier}\n"
                                f"Context: {analysis.business_context}",
            )
            
            # Generate strategy
            strategy_text = await self.llm_service.generate_completion(
                system_prompt=self.prompts.STRATEGY_PLANNER_SYSTEM,
                user_prompt=user_prompt,
                temperature=0.7,
            )
            
            # Parse touchpoints
            touchpoints = await self._parse_touchpoints(
                strategy_text,
                cadence_type,
                analysis.lead_score,
            )
            
            # Build strategy
            strategy_id = f"strat_{uuid.uuid4().hex[:12]}"
            
            strategy = FollowUpStrategy(
                strategy_id=strategy_id,
                lead_id=analysis.lead_id,
                total_touchpoints=len(touchpoints),
                duration_days=touchpoints[-1].day if touchpoints else 0,
                cadence_type=cadence_type,
                touchpoints=touchpoints,
                success_indicators=self._define_success_indicators(analysis.lead_score),
                pause_criteria=self._define_pause_criteria(),
                priority_level=self._determine_priority(analysis.lead_score),
                recommended_approach=self._recommend_approach(analysis),
            )
            
            logger.info(
                f"Strategy planned - "
                f"{strategy.total_touchpoints} touchpoints over {strategy.duration_days} days"
            )
            
            return strategy
            
        except Exception as e:
            logger.error(f"Strategy planning failed: {e}", exc_info=True)
            raise
    
    def _determine_cadence_type(self, lead_score: float) -> str:
        """Determine cadence type based on lead score
        
        Args:
            lead_score: Lead score (0-10)
            
        Returns:
            Cadence type
        """
        if lead_score >= 8.0:
            return "aggressive"
        elif lead_score >= 6.0:
            return "moderate"
        else:
            return "gentle"
    
    async def _parse_touchpoints(
        self,
        strategy_text: str,
        cadence_type: str,
        lead_score: float,
    ) -> List[FollowUpTouchpoint]:
        """Parse touchpoints from strategy text
        
        Args:
            strategy_text: Generated strategy text
            cadence_type: Cadence type
            lead_score: Lead score
            
        Returns:
            List of touchpoints
        """
        # Get default cadence days
        cadence_days = FOLLOW_UP_TEMPLATES.get(cadence_type, [3, 7, 14])
        
        # Define touchpoint sequence
        touchpoints = []
        
        # Touchpoint 1: Quick follow-up
        touchpoints.append(
            FollowUpTouchpoint(
                sequence_number=1,
                day=cadence_days[0],
                channel=TouchpointChannel.EMAIL,
                touchpoint_type=TouchpointType.CHECK_IN,
                subject_angle="Quick follow-up on my previous email",
                content_description="Brief check-in referencing the initial email. Add one additional value point or insight.",
                objective="Keep conversation alive, provide additional value",
            )
        )
        
        # Touchpoint 2: Value add
        if len(cadence_days) > 1:
            touchpoints.append(
                FollowUpTouchpoint(
                    sequence_number=2,
                    day=cadence_days[1],
                    channel=TouchpointChannel.EMAIL,
                    touchpoint_type=TouchpointType.VALUE_ADD,
                    subject_angle="Thought this might be helpful for [Company]",
                    content_description="Share relevant case study, industry report, or specific insight related to their pain points.",
                    objective="Demonstrate expertise and provide tangible value",
                )
            )
        
        # Touchpoint 3: Social proof or different angle
        if len(cadence_days) > 2:
            touchpoints.append(
                FollowUpTouchpoint(
                    sequence_number=3,
                    day=cadence_days[2],
                    channel=TouchpointChannel.LINKEDIN if lead_score >= 7.0 else TouchpointChannel.EMAIL,
                    touchpoint_type=TouchpointType.SOCIAL_PROOF,
                    subject_angle="How [Similar Company] solved [Pain Point]",
                    content_description="Share success story from similar company in their industry. Keep it brief and relevant.",
                    objective="Build credibility through social proof",
                )
            )
        
        # Touchpoint 4: Breakup email (for high-value leads)
        if lead_score >= 7.0 and len(cadence_days) > 2:
            touchpoints.append(
                FollowUpTouchpoint(
                    sequence_number=4,
                    day=cadence_days[-1] + 7,
                    channel=TouchpointChannel.EMAIL,
                    touchpoint_type=TouchpointType.BREAKUP,
                    subject_angle="Should I close your file?",
                    content_description="Polite breakup email acknowledging non-response. Give easy out while leaving door open.",
                    objective="Final attempt - often gets highest response rate",
                )
            )
        
        return touchpoints
    
    def _define_success_indicators(self, lead_score: float) -> List[str]:
        """Define success indicators
        
        Args:
            lead_score: Lead score
            
        Returns:
            List of success indicators
        """
        indicators = [
            "Email open (tracked)",
            "Link click in email",
            "Reply (any response)",
        ]
        
        if lead_score >= 7.0:
            indicators.extend([
                "LinkedIn profile view",
                "Website visit from their company",
                "Forward to colleague",
            ])
        
        return indicators
    
    def _define_pause_criteria(self) -> List[str]:
        """Define pause criteria
        
        Returns:
            List of pause criteria
        """
        return [
            "Explicit unsubscribe or opt-out request",
            "Hard bounce (invalid email)",
            "Reply asking to stop contact",
            "No engagement after all touchpoints",
            "Negative reply or feedback",
        ]
    
    def _determine_priority(self, lead_score: float) -> str:
        """Determine priority level
        
        Args:
            lead_score: Lead score
            
        Returns:
            Priority level
        """
        if lead_score >= 8.0:
            return "High"
        elif lead_score >= 6.0:
            return "Medium"
        else:
            return "Low"
    
    def _recommend_approach(self, analysis: LeadAnalysis) -> str:
        """Recommend overall approach
        
        Args:
            analysis: Lead analysis
            
        Returns:
            Approach recommendation
        """
        if analysis.lead_score >= 8.0:
            return (
                "High-priority lead. Combine email with LinkedIn engagement. "
                "Consider phone follow-up if no response after touchpoint 2. "
                "Personalize heavily and respond quickly to any engagement."
            )
        elif analysis.lead_score >= 6.5:
            return (
                "Solid lead. Stick to email cadence with value-first approach. "
                "Monitor engagement and adjust timing if they open but don't respond. "
                "Consider adding LinkedIn connection request after touchpoint 2."
            )
        else:
            return (
                "Lower priority. Use automated email sequence with moderate personalization. "
                "Focus on providing value and building awareness. "
                "Can extend cadence or move to nurture campaign if no response."
            )