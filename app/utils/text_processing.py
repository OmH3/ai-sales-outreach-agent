"""Text processing utilities"""

import re
from typing import Optional


def clean_text(text: str) -> str:
    """Clean and normalize text
    
    Args:
        text: Input text
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters (keep basic punctuation)
    text = re.sub(r'[^\w\s.,!?-]', '', text)
    
    return text.strip()


def extract_email_from_text(text: str) -> Optional[str]:
    """Extract email address from text
    
    Args:
        text: Input text
        
    Returns:
        Email address or None
    """
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    match = re.search(email_pattern, text)
    
    return match.group(0) if match else None


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to maximum length
    
    Args:
        text: Input text
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)].strip() + suffix


def count_words(text: str) -> int:
    """Count words in text
    
    Args:
        text: Input text
        
    Returns:
        Word count
    """
    if not text:
        return 0
    
    return len(text.split())


def normalize_company_name(company: str) -> str:
    """Normalize company name
    
    Args:
        company: Company name
        
    Returns:
        Normalized company name
    """
    # Remove common suffixes
    suffixes = [" Inc", " Inc.", " LLC", " Ltd", " Corp", " Corporation"]
    normalized = company
    
    for suffix in suffixes:
        if normalized.endswith(suffix):
            normalized = normalized[:-len(suffix)]
    
    return normalized.strip()


def extract_keywords(text: str, max_keywords: int = 5) -> list[str]:
    """Extract keywords from text (simple version)
    
    Args:
        text: Input text
        max_keywords: Maximum keywords to return
        
    Returns:
        List of keywords
    """
    # Remove stop words (simplified)
    stop_words = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to",
        "for", "of", "with", "by", "from", "is", "was", "are", "were",
    }
    
    # Extract words
    words = re.findall(r'\b\w+\b', text.lower())
    
    # Filter and count
    from collections import Counter
    word_counts = Counter(
        word for word in words
        if word not in stop_words and len(word) > 3
    )
    
    # Return top keywords
    return [word for word, count in word_counts.most_common(max_keywords)]