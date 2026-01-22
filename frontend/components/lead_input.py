"""Lead input form component"""

import streamlit as st
from typing import Dict, Any


def render_lead_input_form() -> Dict[str, Any]:
    """Render lead input form
    
    Returns:
        Lead data dictionary
    """
    
    col1, col2 = st.columns(2)
    
    with col1:
        name = st.text_input(
            "Lead Name *",
            placeholder="e.g., Alex Chen",
            help="Full name of the lead"
        )
        
        role = st.text_input(
            "Job Role *",
            placeholder="e.g., Head of Sales",
            help="Current job title"
        )
        
        company = st.text_input(
            "Company *",
            placeholder="e.g., TechFlow CRM",
            help="Company name"
        )
        
        linkedin_url = st.text_input(
            "LinkedIn URL",
            placeholder="https://linkedin.com/in/...",
            help="LinkedIn profile URL (optional)"
        )
    
    with col2:
        industry = st.selectbox(
            "Industry *",
            [
                "B2B SaaS",
                "FinTech",
                "HealthTech",
                "E-commerce",
                "Enterprise Software",
                "MarTech",
                "EdTech",
                "Cybersecurity",
                "AI/ML",
                "Other"
            ],
            help="Industry category"
        )
        
        company_size = st.selectbox(
            "Company Size",
            [
                "1-10 employees",
                "11-50 employees",
                "51-200 employees",
                "201-1000 employees",
                "1000+ employees"
            ],
            help="Approximate company size"
        )
        
        company_website = st.text_input(
            "Company Website",
            placeholder="https://company.com",
            help="Company website URL (optional)"
        )
    
    bio = st.text_area(
        "Bio / Professional Summary",
        placeholder="e.g., Scaling sales operations at fast-growing CRM platform. Previously at Salesforce.",
        help="LinkedIn bio or professional background",
        height=80
    )
    
    additional_context = st.text_area(
        "Additional Context",
        placeholder="e.g., Recently raised Series A funding, hiring sales team",
        help="Any additional relevant information",
        height=60
    )
    
    return {
        "name": name,
        "role": role,
        "company": company,
        "industry": industry,
        "company_size": company_size if company_size else None,
        "bio": bio if bio else None,
        "linkedin_url": linkedin_url if linkedin_url else None,
        "company_website": company_website if company_website else None,
        "additional_context": additional_context if additional_context else None,
    }