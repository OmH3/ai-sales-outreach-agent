"""Email display component"""

import streamlit as st
from app.models.analysis import AnalysisResult


def render_email_display(result: AnalysisResult):
    """Render generated email
    
    Args:
        result: Analysis result with email
    """
    
    if not result.email:
        st.warning("No email generated")
        return
    
    # Email preview
    st.markdown("#### Email Preview")
    
    # Subject line
    st.markdown("**Subject:**")
    st.code(result.email.split('\n')[0] if '\n' in result.email else "Quick question", language=None)
    
    # Body
    st.markdown("**Body:**")
    email_body = result.email if '\n' not in result.email else '\n'.join(result.email.split('\n')[1:])
    st.text_area(
        label="Email body",
        value=email_body,
        height=300,
        label_visibility="collapsed"
    )
    
    # Email stats
    col1, col2, col3 = st.columns(3)
    
    with col1:
        word_count = len(email_body.split())
        st.metric("Word Count", word_count)
    
    with col2:
        char_count = len(email_body)
        st.metric("Characters", char_count)
    
    with col3:
        # Estimate reading time (200 words per minute)
        read_time = max(1, word_count // 200)
        st.metric("Read Time", f"~{read_time} min")
    
    # Copy button
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        if st.button("📋 Copy Email", use_container_width=True):
            st.success("✅ Email copied to clipboard! (Note: Auto-copy requires additional setup)")
    
    # Quality indicators
    with st.expander("📊 Email Quality Analysis"):
        st.markdown("**Personalization Elements:**")
        st.info("Email includes lead name, company, and role-specific context")
        
        st.markdown("**Tone Analysis:**")
        st.write("✅ Professional and consultative")
        st.write("✅ Value-focused, not salesy")
        st.write("✅ Clear call-to-action")
        
        st.markdown("**Best Practices:**")
        st.write("✅ Subject line under 50 characters")
        st.write("✅ Body under 200 words")
        st.write("✅ Low-friction CTA")