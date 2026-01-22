"""Follow-up strategy display component"""

import streamlit as st
from app.models.analysis import AnalysisResult


def render_strategy_display(result: AnalysisResult):
    """Render follow-up strategy
    
    Args:
        result: Analysis result with strategy
    """
    
    if not result.follow_up_strategy:
        st.warning("No follow-up strategy generated")
        return
    
    strategy = result.follow_up_strategy
    
    # Strategy overview
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Touchpoints", strategy.get("total_touchpoints", 0))
    
    with col2:
        st.metric("Duration", f"{strategy.get('duration_days', 0)} days")
    
    with col3:
        cadence = strategy.get("cadence_type", "moderate").capitalize()
        st.metric("Cadence Type", cadence)
    
    st.markdown("---")
    
    # Touchpoints timeline
    st.markdown("#### 📅 Follow-up Timeline")
    
    touchpoints = strategy.get("touchpoints", [])
    
    if touchpoints:
        for touchpoint in touchpoints:
            with st.container():
                col1, col2 = st.columns([1, 4])
                
                with col1:
                    st.markdown(f"**Day {touchpoint.get('day', 0)}**")
                    channel = touchpoint.get('channel', 'email').capitalize()
                    st.markdown(f"📧 {channel}")
                
                with col2:
                    st.markdown(f"**{touchpoint.get('subject_angle', 'Follow-up')}**")
                    st.write(touchpoint.get('content_description', ''))
                    st.caption(f"🎯 Objective: {touchpoint.get('objective', '')}")
                
                st.markdown("---")
    else:
        st.info("No touchpoints defined")
    
    # Success indicators
    with st.expander("✅ Success Indicators"):
        indicators = strategy.get("success_indicators", [])
        if indicators:
            for indicator in indicators:
                st.markdown(f"• {indicator}")
        else:
            st.info("No indicators defined")
    
    # Pause criteria
    with st.expander("🛑 Pause Criteria"):
        criteria = strategy.get("pause_criteria", [])
        if criteria:
            for criterion in criteria:
                st.markdown(f"• {criterion}")
        else:
            st.info("No criteria defined")
    
    # Overall approach
    st.markdown("---")
    st.markdown("#### 💡 Recommended Approach")
    approach = strategy.get("recommended_approach", "No specific recommendation")
    st.info(approach)