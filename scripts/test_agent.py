"""Quick script to test agent functionality"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models.lead import LeadInput
from app.agents.orchestrator import SalesOrchestrator


async def test_agent():
    """Test the sales agent with a sample lead"""
    
    # Sample lead
    lead = LeadInput(
        name="Alex Chen",
        role="Head of Sales",
        company="TechFlow CRM",
        industry="B2B SaaS",
        company_size="50 employees",
        bio="Scaling sales operations at fast-growing CRM platform. Previously at Salesforce.",
        additional_context="Recently raised Series A funding, hiring sales team"
    )
    
    print("=" * 80)
    print("🤖 Testing Sales Outreach Agent")
    print("=" * 80)
    print(f"\n📝 Lead: {lead.name} ({lead.role} at {lead.company})")
    print(f"🏢 Industry: {lead.industry}")
    print(f"📊 Size: {lead.company_size}\n")
    
    # Create orchestrator
    orchestrator = SalesOrchestrator()
    
    # Process lead
    print("🔄 Processing lead...\n")
    result = await orchestrator.process_lead(lead)
    
    # Display results
    print("=" * 80)
    print("📊 RESULTS")
    print("=" * 80)
    
    print(f"\n🎯 Lead Score: {result.lead_score.overall_score}/10 ({result.lead_score.quality_tier})")
    print(f"⚡ Priority: {result.lead_score.priority_level}")
    print(f"⏱️  Processing Time: {result.processing_time_seconds:.2f}s")
    
    print("\n💼 Pain Points:")
    for i, pain_point in enumerate(result.pain_points, 1):
        print(f"  {i}. {pain_point.description}")
    
    print("\n📡 Intent Signals:")
    for signal in result.intent_signals:
        print(f"  • {signal}")
    
    print("\n✉️ Generated Email:")
    print("-" * 80)
    print(result.email[:500] + "..." if len(result.email) > 500 else result.email)
    print("-" * 80)
    
    if result.follow_up_strategy:
        print(f"\n📅 Follow-up Strategy: {result.follow_up_strategy.get('total_touchpoints', 0)} touchpoints over {result.follow_up_strategy.get('duration_days', 0)} days")
    
    print("\n" + "=" * 80)
    print("✅ Test Complete!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_agent())