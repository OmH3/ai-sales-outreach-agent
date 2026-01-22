"""Streamlit frontend for Sales Outreach Agent"""

import streamlit as st
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models.lead import LeadInput
from app.agents.orchestrator import SalesOrchestrator
from frontend.components.lead_input import render_lead_input_form
from frontend.components.analysis_display import render_analysis_display
from frontend.components.email_display import render_email_display
from frontend.components.strategy_display import render_strategy_display


# Page config
st.set_page_config(
    page_title="AI Sales Outreach Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        padding: 1rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">🤖 AI Sales Outreach Agent</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <p style="font-size: 1.2rem; color: #666;">
            Intelligent lead analysis • Personalized email generation • Follow-up strategy planning
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.image("https://via.placeholder.com/200x80/1f77b4/ffffff?text=Sales+AI", use_container_width=True)
        st.markdown("---")
        
        st.markdown("### 🎯 How It Works")
        st.markdown("""
        1. **Enter Lead Info** - Provide basic details about your lead
        2. **AI Analysis** - Our agent analyzes pain points and fit
        3. **Email Generation** - Get personalized cold emails
        4. **Follow-up Plan** - Receive strategic follow-up sequence
        """)
        
        st.markdown("---")
        st.markdown("### ⚙️ Settings")
        
        email_tone = st.selectbox(
            "Email Tone",
            ["consultative", "professional", "conversational"],
            help="Choose the tone for generated emails"
        )
        
        include_variations = st.checkbox(
            "Generate A/B Variations",
            value=False,
            help="Generate multiple email variations"
        )
        
        st.markdown("---")
        st.markdown("### 📊 Stats")
        if "processed_count" not in st.session_state:
            st.session_state.processed_count = 0
        st.metric("Leads Processed", st.session_state.processed_count)
    
    # Main content
    tab1, tab2, tab3 = st.tabs(["🎯 Single Lead", "📦 Batch Process", "ℹ️ About"])
    
    with tab1:
        render_single_lead_flow(email_tone, include_variations)
    
    with tab2:
        render_batch_process()
    
    with tab3:
        render_about_section()


def render_single_lead_flow(email_tone: str, include_variations: bool):
    """Render single lead processing flow"""
    
    st.markdown("## Enter Lead Information")
    
    # Lead input form
    lead_data = render_lead_input_form()
    
    if st.button("🚀 Analyze Lead & Generate Outreach", type="primary", use_container_width=True):
        if not all([lead_data.get("name"), lead_data.get("role"), 
                   lead_data.get("company"), lead_data.get("industry")]):
            st.error("❌ Please fill in all required fields (Name, Role, Company, Industry)")
            return
        
        # Create lead input
        try:
            lead = LeadInput(**lead_data)
        except Exception as e:
            st.error(f"❌ Invalid input: {str(e)}")
            return
        
        # Process lead
        with st.spinner("🤖 AI Agent is working..."):
            try:
                # Run async orchestrator
                orchestrator = SalesOrchestrator()
                result = asyncio.run(orchestrator.process_lead(lead, include_variations))
                
                # Update stats
                st.session_state.processed_count += 1
                
                # Display success
                st.success("✅ Lead processed successfully!")
                
                # Display results in columns
                st.markdown("---")
                st.markdown("## 📊 Results")
                
                # Analysis
                st.markdown("### 🔍 Lead Analysis")
                render_analysis_display(result)
                
                st.markdown("---")
                
                # Email
                st.markdown("### ✉️ Generated Email")
                if result.email:
                    render_email_display(result)
                else:
                    st.warning("No email generated")
                
                st.markdown("---")
                
                # Strategy
                st.markdown("### 📅 Follow-up Strategy")
                if result.follow_up_strategy:
                    render_strategy_display(result)
                else:
                    st.warning("No strategy generated")
                
            except Exception as e:
                st.error(f"❌ Error processing lead: {str(e)}")
                import traceback
                with st.expander("Error Details"):
                    st.code(traceback.format_exc())


def render_batch_process():
    """Render batch processing interface"""
    
    st.markdown("## Batch Lead Processing")
    st.info("📦 Upload a CSV file with multiple leads for batch processing")
    
    uploaded_file = st.file_uploader(
        "Upload CSV file",
        type=["csv"],
        help="CSV should have columns: name, role, company, industry, company_size (optional), bio (optional)"
    )
    
    if uploaded_file:
        import pandas as pd
        
        try:
            df = pd.read_csv(uploaded_file)
            st.success(f"✅ Loaded {len(df)} leads")
            
            st.dataframe(df.head(10), use_container_width=True)
            
            if st.button("🚀 Process All Leads", type="primary"):
                st.warning("⚠️ Batch processing not fully implemented in this demo")
                st.info("In production, this would process all leads concurrently and save results to a database")
                
        except Exception as e:
            st.error(f"❌ Error loading CSV: {str(e)}")
    
    # Sample CSV download
    st.markdown("---")
    st.markdown("### 📥 Download Sample CSV")
    
    sample_csv = """name,role,company,industry,company_size,bio
Alex Chen,Head of Sales,TechFlow CRM,B2B SaaS,50 employees,Scaling sales operations at fast-growing CRM platform
Sarah Johnson,VP Marketing,DataCore,FinTech,200 employees,Leading marketing team at financial data analytics company
Mike Williams,CEO,StartupXYZ,E-commerce,25 employees,Founder building next-gen e-commerce platform
"""
    
    st.download_button(
        label="📄 Download Sample CSV",
        data=sample_csv,
        file_name="sample_leads.csv",
        mime="text/csv",
    )


def render_about_section():
    """Render about section"""
    
    st.markdown("## About This Project")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🎯 What It Does")
        st.markdown("""
        This AI-powered sales outreach agent:
        
        - **Analyzes leads** to identify pain points and buying signals
        - **Scores lead quality** using multi-factor assessment
        - **Generates personalized emails** tailored to each lead
        - **Plans follow-up strategies** with optimal timing and content
        - **Provides actionable insights** for sales teams
        """)
        
        st.markdown("### 🧠 How It Works")
        st.markdown("""
        1. **Lead Analysis Agent** - Extracts insights from lead data
        2. **Pain Point Extractor** - Identifies specific challenges
        3. **Email Generator Agent** - Creates personalized outreach
        4. **Strategy Planner Agent** - Designs follow-up sequences
        5. **Lead Scorer** - Assigns quality scores (0-10)
        """)
    
    with col2:
        st.markdown("### 🛠️ Tech Stack")
        st.markdown("""
        - **LLM**: Llama 3.1 (70B) via Groq
        - **Framework**: LangGraph + LangChain
        - **Orchestration**: Multi-agent workflow
        - **Backend**: FastAPI (async)
        - **Frontend**: Streamlit
        - **Tools**: Function calling, prompt engineering
        """)
        
        st.markdown("### 📈 Key Features")
        st.markdown("""
        - ✅ Multi-agent orchestration with LangGraph
        - ✅ Intelligent lead scoring (0-10 scale)
        - ✅ Context-aware email generation
        - ✅ A/B testing variations
        - ✅ Strategic follow-up planning
        - ✅ Real-time processing
        - ✅ Production-ready architecture
        """)
    
    st.markdown("---")
    
    st.markdown("### 🚀 Use Cases")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### B2B Sales Teams")
        st.markdown("Automate initial outreach to qualified leads with personalized messaging")
    
    with col2:
        st.markdown("#### SDR/BDR Teams")
        st.markdown("Scale prospecting efforts with AI-generated, contextual emails")
    
    with col3:
        st.markdown("#### Growth Teams")
        st.markdown("Optimize conversion rates with data-driven follow-up strategies")
    
    st.markdown("---")
    
    st.markdown("### 📝 Resume Highlights")
    st.code("""
• Built multi-agent sales automation system using LangGraph for orchestrated 
  lead analysis, email generation, and follow-up strategy planning

• Implemented tool-calling workflows with function orchestration for dynamic 
  lead scoring and personalization (0-10 scale with multi-factor analysis)

• Designed business-aware prompt engineering pipelines that adapt messaging 
  based on company size, industry, role, and growth stage

• Deployed production FastAPI + Streamlit stack with async agent execution 
  and real-time results (sub-10s processing time)

Tech: Llama 3.1 (70B), LangGraph, LangChain, FastAPI, Streamlit, Groq
    """, language="text")


if __name__ == "__main__":
    main()