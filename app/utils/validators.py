"""Input validation utilities"""

import re
from typing import Optional, Tuple
from app.models.lead import LeadInput


def validate_email(email: str) -> bool:
    """Validate email address format
    
    Args:
        email: Email address
        
    Returns:
        True if valid
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_url(url: str) -> bool:
    """Validate URL format
    
    Args:
        url: URL string
        
    Returns:
        True if valid
    """
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url, re.IGNORECASE))


def validate_lead_input(lead: LeadInput) -> Tuple[bool, Optional[str]]:
    """Validate lead input data
    
    Args:
        lead: Lead input model
        
    Returns:
        (is_valid, error_message)
    """
    # Check required fields
    if not lead.name or len(lead.name.strip()) < 2:
        return False, "Name must be at least 2 characters"
    
    if not lead.role or len(lead.role.strip()) < 2:
        return False, "Role must be at least 2 characters"
    
    if not lead.company or len(lead.company.strip()) < 2:
        return False, "Company must be at least 2 characters"
    
    if not lead.industry or len(lead.industry.strip()) < 2:
        return False, "Industry must be at least 2 characters"
    
    # Validate URLs if provided
    if lead.linkedin_url and not validate_url(lead.linkedin_url):
        return False, "Invalid LinkedIn URL format"
    
    if lead.company_website and not validate_url(lead.company_website):
        return False, "Invalid company website URL format"
    
    return True, None


def sanitize_input(text: str, max_length: int = 1000) -> str:
    """Sanitize user input
    
    Args:
        text: Input text
        max_length: Maximum allowed length
        
    Returns:
        Sanitized text
    """
    if not text:
        return ""
    
    # Truncate
    text = text[:max_length]
    
    # Remove potential injection patterns
    text = re.sub(r'<script.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r'javascript:', '', text, flags=re.IGNORECASE)
    
    # Clean whitespace
    text = ' '.join(text.split())
    
    return text.strip()