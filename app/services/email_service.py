"""Email generation service"""

from typing import Optional, Dict, Any
from app.models.lead import LeadInput, LeadAnalysis
from app.models.email import EmailOutput, EmailVariation
from app.services.llm_service import LLMService
from app.core.prompts import PromptTemplates
from app.utils.logger import get_logger
from datetime import datetime
import re

logger = get_logger(__name__)


class EmailService:
    """Service for generating personalized sales emails"""
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        """Initialize email service
        
        Args:
            llm_service: LLM service instance
        """
        self.llm_service = llm_service or LLMService()
        self.prompts = PromptTemplates()
        logger.info("EmailService initialized")
    
    async def generate_email(
        self,
        lead: LeadInput,
        analysis: LeadAnalysis,
        tone: str = "consultative",
    ) -> EmailOutput:
        """Generate personalized cold email
        
        Args:
            lead: Lead input data
            analysis: Lead analysis results
            tone: Email tone (professional/conversational/consultative)
            
        Returns:
            Generated email
        """
        try:
            logger.info(f"Generating email for {lead.name} with {tone} tone")
            
            # Format analysis insights
            analysis_insights = self._format_analysis_insights(analysis)
            pain_points_str = "\n".join([f"- {pp}" for pp in analysis.pain_points[:3]])
            hooks_str = "\n".join([f"- {hook}" for hook in analysis.personalization_hooks[:3]])
            
            # Format email generation prompt
            user_prompt = self.prompts.format_prompt(
                self.prompts.EMAIL_GENERATOR_PROMPT,
                name=lead.name,
                role=lead.role,
                company=lead.company,
                industry=lead.industry,
                analysis_insights=analysis_insights,
                pain_points=pain_points_str,
                personalization_hooks=hooks_str,
                tone=tone,
            )
            
            # Generate email
            email_text = await self.llm_service.generate_completion(
                system_prompt=self.prompts.EMAIL_GENERATOR_SYSTEM,
                user_prompt=user_prompt,
                temperature=0.8,  # Higher for creativity
            )
            
            # Parse email components
            subject, body, cta = self._parse_email_components(email_text)
            
            # Extract personalization elements
            personalization_elements = self._extract_personalization_elements(
                body,
                lead,
                analysis,
            )
            
            # Create output
            email_output = EmailOutput(
                subject_line=subject,
                email_body=body,
                tone=tone,
                word_count=len(body.split()),
                personalization_elements=personalization_elements,
                cta=cta,
                generated_at=datetime.utcnow(),
            )
            
            logger.info(f"Email generated: {email_output.word_count} words")
            return email_output
            
        except Exception as e:
            logger.error(f"Error generating email: {e}", exc_info=True)
            raise
    
    async def generate_variations(
        self,
        lead: LeadInput,
        analysis: LeadAnalysis,
        num_variations: int = 2,
    ) -> EmailVariation:
        """Generate multiple email variations for A/B testing
        
        Args:
            lead: Lead input data
            analysis: Lead analysis results
            num_variations: Number of variations to generate
            
        Returns:
            Email variations
        """
        try:
            logger.info(f"Generating {num_variations + 1} email variations")
            
            # Generate primary email (consultative)
            primary = await self.generate_email(lead, analysis, tone="consultative")
            
            # Generate variations with different tones
            tones = ["professional", "conversational"]
            variations = []
            
            for i, tone in enumerate(tones[:num_variations]):
                try:
                    variation = await self.generate_email(lead, analysis, tone=tone)
                    variations.append(variation)
                except Exception as e:
                    logger.warning(f"Failed to generate variation {i}: {e}")
            
            return EmailVariation(
                primary_email=primary,
                variations=variations,
                recommended_variant="primary",
            )
            
        except Exception as e:
            logger.error(f"Error generating variations: {e}")
            raise
    
    def _format_analysis_insights(self, analysis: LeadAnalysis) -> str:
        """Format analysis insights for prompt
        
        Args:
            analysis: Lead analysis
            
        Returns:
            Formatted insights string
        """
        insights = []
        
        insights.append(f"Lead Score: {analysis.lead_score}/10 ({analysis.quality_tier})")
        insights.append(f"Context: {analysis.business_context}")
        
        if analysis.intent_signals:
            insights.append(f"Intent Signals: {', '.join(analysis.intent_signals[:2])}")
        
        return "\n".join(insights)
    
    def _parse_email_components(self, email_text: str) -> tuple[str, str, str]:
        """Parse email into subject, body, and CTA
        
        Args:
            email_text: Raw email text
            
        Returns:
            (subject, body, cta)
        """
        try:
            # Extract subject line
            subject_match = re.search(
                r"(?:Subject|SUBJECT):\s*(.+?)(?:\n|$)",
                email_text,
                re.IGNORECASE
            )
            subject = subject_match.group(1).strip() if subject_match else "Quick question"
            
            # Remove subject line from body
            body = re.sub(
                r"(?:Subject|SUBJECT):\s*.+?(?:\n|$)",
                "",
                email_text,
                flags=re.IGNORECASE
            ).strip()
            
            # Extract CTA (usually last sentence or paragraph)
            sentences = body.split(".")
            cta = sentences[-1].strip() if sentences else "Would love to hear your thoughts"
            
            # Clean up body
            body = self._clean_email_body(body)
            
            return subject, body, cta
            
        except Exception as e:
            logger.warning(f"Error parsing email components: {e}")
            return "Quick question", email_text, "Would you be open to a chat?"
    
    def _clean_email_body(self, body: str) -> str:
        """Clean and format email body
        
        Args:
            body: Raw body text
            
        Returns:
            Cleaned body
        """
        # Remove markdown artifacts
        body = re.sub(r'\*\*(.+?)\*\*', r'\1', body)  # Bold
        body = re.sub(r'\*(.+?)\*', r'\1', body)  # Italic
        body = re.sub(r'```.*?```', '', body, flags=re.DOTALL)  # Code blocks
        
        # Fix spacing
        body = re.sub(r'\n{3,}', '\n\n', body)  # Max 2 newlines
        body = body.strip()
        
        return body
    
    def _extract_personalization_elements(
        self,
        body: str,
        lead: LeadInput,
        analysis: LeadAnalysis,
    ) -> list[str]:
        """Extract personalization elements from email
        
        Args:
            body: Email body
            lead: Lead input
            analysis: Analysis results
            
        Returns:
            List of personalization elements
        """
        elements = []
        
        body_lower = body.lower()
        
        # Check for name usage
        if lead.name.lower() in body_lower:
            elements.append(f"Used lead's name ({lead.name})")
        
        # Check for company mention
        if lead.company.lower() in body_lower:
            elements.append(f"Referenced company ({lead.company})")
        
        # Check for role mention
        if lead.role.lower() in body_lower:
            elements.append(f"Mentioned role ({lead.role})")
        
        # Check for pain point reference
        for pain_point in analysis.pain_points[:2]:
            # Check if any significant words from pain point are in email
            keywords = [w for w in pain_point.split() if len(w) > 5]
            if any(kw.lower() in body_lower for kw in keywords):
                elements.append(f"Referenced pain point: {pain_point[:50]}...")
                break
        
        # Check for context usage
        context=None
        if getattr(lead, "additional_context", None):
            context = lead.additional_context
        elif getattr(analysis, "lead_input", None) and getattr(analysis.lead_input, "additional_context", None):
            context = analysis.lead_input.additional_context
            
        if context and len(context) > 10:
            context_words = analysis.additional_context.split()[:3]
            if any(w.lower() in body_lower for w in context_words):
                elements.append("Used additional context")
        
        return elements[:5]  # Max 5
    
    async def validate_email(self, email: EmailOutput) -> tuple[bool, list[str]]:
        """Validate email quality
        
        Args:
            email: Email output
            
        Returns:
            (is_valid, list of issues)
        """
        issues = []
        
        # Check subject line
        if len(email.subject_line) < 10:
            issues.append("Subject line too short")
        elif len(email.subject_line) > 80:
            issues.append("Subject line too long")
        
        # Check body length
        if email.word_count < 50:
            issues.append("Email too short (< 50 words)")
        elif email.word_count > 250:
            issues.append("Email too long (> 250 words)")
        
        # Check personalization
        if len(email.personalization_elements) < 2:
            issues.append("Insufficient personalization")
        
        # Check for spam triggers
        spam_words = ["free", "guarantee", "click here", "act now", "limited time"]
        body_lower = email.email_body.lower()
        spam_found = [word for word in spam_words if word in body_lower]
        if spam_found:
            issues.append(f"Potential spam triggers: {', '.join(spam_found)}")
        
        is_valid = len(issues) == 0
        
        return is_valid, issues