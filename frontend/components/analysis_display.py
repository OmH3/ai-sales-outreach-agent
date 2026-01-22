"""Analysis results display component"""

import streamlit as st
from app.models.analysis import AnalysisResult


def render_analysis_display(result: AnalysisResult):
    """Render analysis results
    
    Args:
        result: Analysis result object
    """
    
    # Lead Score
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        score = result.lead_score.overall_score
        score_color = "#28a745" if score >= 7.5 else "#ffc107" if score >= 5 else "#dc3545"
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="color: {score_color}; margin: 0;">{score}/10</h3>
            <p style="margin: 0; color: #666;">Lead Score</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        quality = result.lead_score.quality_tier
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="margin: 0;">{quality}</h3>
            <p style="margin: 0; color: #666;">Quality Tier</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        priority = result.lead_score.priority_level
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="margin: 0;">{priority}</h3>
            <p style="margin: 0; color: #666;">Priority</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        processing_time = result.processing_time_seconds or 0
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="margin: 0;">{processing_time:.1f}s</h3>
            <p style="margin: 0; color: #666;">Processing Time</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Score Breakdown
    with st.expander("📊 Score Breakdown", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Score Components:**")
            breakdown = result.lead_score
            st.write(f"🎯 Role Seniority: {breakdown.role_seniority_score:.2f}/2.5")
            st.write(f"🏢 Company Size: {breakdown.company_size_score:.2f}/2.0")
            st.write(f"🏭 Industry Fit: {breakdown.industry_fit_score:.2f}/2.0")
            st.write(f"💡 Intent Signals: {breakdown.intent_signals_score:.2f}/2.0")
            st.write(f"📝 Data Quality: {breakdown.data_completeness_score:.2f}/1.5")
        
        with col2:
            st.markdown("**Reasoning:**")
            st.write(result.lead_score.reasoning)
    
    # Pain Points
    with st.expander("💼 Pain Points", expanded=True):
        if result.pain_points:
            for i, pain_point in enumerate(result.pain_points, 1):
                st.markdown(f"""
                <div class="warning-box">
                    <strong>{i}. {pain_point.description}</strong><br>
                    <small>Relevance: {pain_point.relevance_score*100:.0f}% | Urgency: {pain_point.urgency}</small><br>
                    <em>{pain_point.reasoning}</em>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No pain points identified")
    
    # Intent Signals
    with st.expander("📡 Intent Signals", expanded=False):
        if result.intent_signals:
            for signal in result.intent_signals:
                st.markdown(f"✅ {signal}")
        else:
            st.info("No strong intent signals detected")
    
    # Context & Hooks
    col1, col2 = st.columns(2)
    
    with col1:
        with st.expander("🎯 Personalization Hooks"):
            if result.personalization_hooks:
                for hook in result.personalization_hooks:
                    st.markdown(f"• {hook}")
            else:
                st.info("No specific hooks identified")
    
    with col2:
        with st.expander("📋 Business Context"):
            st.write(result.business_context or "No additional context")
    
    # Strengths & Weaknesses
    with st.expander("⚡ Strengths & Weaknesses", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Strengths:**")
            if result.lead_score.strengths:
                for strength in result.lead_score.strengths:
                    st.markdown(f"✅ {strength}")
            else:
                st.info("No notable strengths")
        
        with col2:
            st.markdown("**Weaknesses:**")
            if result.lead_score.weaknesses:
                for weakness in result.lead_score.weaknesses:
                    st.markdown(f"⚠️ {weakness}")
            else:
                st.success("No notable weaknesses")
    
    # Recommendation
    st.markdown("---")
    st.markdown("**💡 Recommended Action:**")
    st.info(result.lead_score.recommended_action)