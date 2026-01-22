"""Main orchestrator for sales outreach agent workflow"""

from typing import TypedDict, Annotated, Sequence, Optional, Dict, Any
from langgraph.graph import Graph, StateGraph, END
from langgraph.prebuilt import ToolExecutor
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, FunctionMessage
import operator
from datetime import datetime
import uuid

from app.models.lead import LeadInput, LeadAnalysis
from app.models.email import EmailOutput
from app.models.strategy import FollowUpStrategy
from app.models.analysis import AnalysisResult, LeadScore
from app.agents.lead_analyzer import LeadAnalyzerAgent
from app.agents.email_generator import EmailGeneratorAgent
from app.agents.strategy_planner import StrategyPlannerAgent
from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AgentState(TypedDict):
    """State passed between agents in the workflow"""
    
    # Input
    lead_input: LeadInput
    
    # Analysis results
    lead_analysis: Optional[LeadAnalysis]
    
    # Generated outputs
    email_output: Optional[EmailOutput]
    follow_up_strategy: Optional[FollowUpStrategy]
    
    # Workflow metadata
    current_step: str
    messages: Annotated[Sequence[BaseMessage], operator.add]
    errors: list[str]
    
    # Timing
    started_at: datetime
    completed_at: Optional[datetime]


class SalesOrchestrator:
    """Main orchestrator for sales outreach agent system
    
    Coordinates the workflow:
    1. Lead Analysis
    2. Email Generation
    3. Follow-up Strategy Planning
    """
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        """Initialize orchestrator
        
        Args:
            llm_service: LLM service instance
        """
        self.llm_service = llm_service or LLMService()
        
        # Initialize agents
        self.lead_analyzer = LeadAnalyzerAgent(self.llm_service)
        self.email_generator = EmailGeneratorAgent(self.llm_service)
        self.strategy_planner = StrategyPlannerAgent(self.llm_service)
        
        # Build workflow graph
        self.workflow = self._build_workflow()
        
        logger.info("SalesOrchestrator initialized")
    
    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow
        
        Returns:
            Compiled workflow graph
        """
        # Create state graph
        workflow = StateGraph(AgentState)
        
        # Add nodes (agents)
        workflow.add_node("analyze_lead", self._analyze_lead_node)
        workflow.add_node("generate_email", self._generate_email_node)
        workflow.add_node("plan_strategy", self._plan_strategy_node)
        workflow.add_node("finalize", self._finalize_node)
        
        # Define edges (workflow flow)
        workflow.set_entry_point("analyze_lead")
        
        workflow.add_edge("analyze_lead", "generate_email")
        workflow.add_edge("generate_email", "plan_strategy")
        workflow.add_edge("plan_strategy", "finalize")
        workflow.add_edge("finalize", END)
        
        # Compile graph
        return workflow.compile()
    
    async def _analyze_lead_node(self, state: AgentState) -> AgentState:
        """Node: Analyze lead
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state
        """
        try:
            logger.info(f"[ANALYZE] Starting lead analysis for {state['lead_input'].name}")
            
            # Run lead analyzer agent
            analysis = await self.lead_analyzer.analyze(state["lead_input"])
            
            state["lead_analysis"] = analysis
            state["current_step"] = "analyze_lead"
            state["messages"].append(
                AIMessage(content=f"✓ Lead analyzed - Score: {analysis.lead_score}/10")
            )
            
            logger.info(f"[ANALYZE] Complete - Score: {analysis.lead_score}/10")
            
        except Exception as e:
            logger.error(f"[ANALYZE] Error: {e}", exc_info=True)
            state["errors"].append(f"Analysis error: {str(e)}")
            state["messages"].append(
                AIMessage(content=f"✗ Analysis failed: {str(e)}")
            )
        
        return state
    
    async def _generate_email_node(self, state: AgentState) -> AgentState:
        """Node: Generate email
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state
        """
        try:
            logger.info(f"[EMAIL] Starting email generation")
            
            if not state.get("lead_analysis"):
                raise ValueError("Lead analysis required before email generation")
            
            # Run email generator agent
            email = await self.email_generator.generate(
                lead=state["lead_input"],
                analysis=state["lead_analysis"],
            )
            
            state["email_output"] = email
            state["current_step"] = "generate_email"
            state["messages"].append(
                AIMessage(content=f"✓ Email generated - {email.word_count} words")
            )
            
            logger.info(f"[EMAIL] Complete - {email.word_count} words")
            
        except Exception as e:
            logger.error(f"[EMAIL] Error: {e}", exc_info=True)
            state["errors"].append(f"Email generation error: {str(e)}")
            state["messages"].append(
                AIMessage(content=f"✗ Email generation failed: {str(e)}")
            )
        
        return state
    
    async def _plan_strategy_node(self, state: AgentState) -> AgentState:
        """Node: Plan follow-up strategy
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state
        """
        try:
            logger.info(f"[STRATEGY] Starting strategy planning")
            
            if not state.get("lead_analysis") or not state.get("email_output"):
                raise ValueError("Analysis and email required before strategy planning")
            
            # Run strategy planner agent
            strategy = await self.strategy_planner.plan(
                lead=state["lead_input"],
                analysis=state["lead_analysis"],
                initial_email=state["email_output"],
            )
            
            state["follow_up_strategy"] = strategy
            state["current_step"] = "plan_strategy"
            state["messages"].append(
                AIMessage(content=f"✓ Strategy planned - {strategy.total_touchpoints} touchpoints")
            )
            
            logger.info(f"[STRATEGY] Complete - {strategy.total_touchpoints} touchpoints")
            
        except Exception as e:
            logger.error(f"[STRATEGY] Error: {e}", exc_info=True)
            state["errors"].append(f"Strategy planning error: {str(e)}")
            state["messages"].append(
                AIMessage(content=f"✗ Strategy planning failed: {str(e)}")
            )
        
        return state
    
    async def _finalize_node(self, state: AgentState) -> AgentState:
        """Node: Finalize results
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state
        """
        state["completed_at"] = datetime.utcnow()
        state["current_step"] = "completed"
        
        elapsed = (state["completed_at"] - state["started_at"]).total_seconds()
        
        logger.info(f"[WORKFLOW] Completed in {elapsed:.2f}s")
        
        state["messages"].append(
            AIMessage(content=f"✓ Workflow complete in {elapsed:.2f}s")
        )
        
        return state
    
    async def process_lead(
        self,
        lead: LeadInput,
        include_variations: bool = False,
    ) -> AnalysisResult:
        """Process a lead through the complete workflow
        
        Args:
            lead: Lead input data
            include_variations: Generate email variations for A/B testing
            
        Returns:
            Complete analysis result
        """
        try:
            logger.info(f"=== Starting workflow for {lead.name} ===")
            
            # Initialize state
            initial_state: AgentState = {
                "lead_input": lead,
                "lead_analysis": None,
                "email_output": None,
                "follow_up_strategy": None,
                "current_step": "initialized",
                "messages": [HumanMessage(content=f"Process lead: {lead.name}")],
                "errors": [],
                "started_at": datetime.utcnow(),
                "completed_at": None,
            }
            
            # Run workflow
            final_state = await self.workflow.ainvoke(initial_state)
            
            # Check for errors
            if final_state["errors"]:
                logger.warning(f"Workflow completed with errors: {final_state['errors']}")
            
            # Build result
            analysis_id = f"analysis_{uuid.uuid4().hex[:12]}"
            
            # Extract pain points as PainPoint models
            from app.models.analysis import PainPoint
            pain_points_models = [
                PainPoint(
                    description=pp,
                    relevance_score=0.8,
                    urgency="High" if i == 0 else "Medium",
                    reasoning="Extracted from lead analysis",
                )
                for i, pp in enumerate(final_state["lead_analysis"].pain_points)
            ] if final_state["lead_analysis"] else []
            
            # Get lead score details
            lead_score_details = None
            if final_state["lead_analysis"]:
                from app.services.scoring_service import ScoringService
                scoring_service = ScoringService(self.llm_service)
                lead_score_details = await scoring_service.score_lead(lead)
            
            result = AnalysisResult(
                analysis_id=analysis_id,
                lead_id=final_state["lead_analysis"].lead_id if final_state["lead_analysis"] else "unknown",
                pain_points=pain_points_models,
                intent_signals=final_state["lead_analysis"].intent_signals if final_state["lead_analysis"] else [],
                business_context=final_state["lead_analysis"].business_context if final_state["lead_analysis"] else "",
                personalization_hooks=final_state["lead_analysis"].personalization_hooks if final_state["lead_analysis"] else [],
                lead_score=lead_score_details,
                email=final_state["email_output"].email_body if final_state["email_output"] else None,
                follow_up_strategy=final_state["follow_up_strategy"].model_dump() if final_state["follow_up_strategy"] else None,
                analyzed_at=final_state["started_at"],
                processing_time_seconds=(
                    final_state["completed_at"] - final_state["started_at"]
                ).total_seconds() if final_state["completed_at"] else None,
            )
            
            logger.info(f"=== Workflow complete for {lead.name} ===")
            return result
            
        except Exception as e:
            logger.error(f"Orchestrator error: {e}", exc_info=True)
            raise
    
    async def process_batch(
        self,
        leads: list[LeadInput],
        max_concurrent: int = 3,
    ) -> list[AnalysisResult]:
        """Process multiple leads concurrently
        
        Args:
            leads: List of leads to process
            max_concurrent: Maximum concurrent workflows
            
        Returns:
            List of analysis results
        """
        import asyncio
        
        logger.info(f"Processing batch of {len(leads)} leads")
        
        # Use semaphore to limit concurrency
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def process_with_semaphore(lead: LeadInput):
            async with semaphore:
                try:
                    return await self.process_lead(lead)
                except Exception as e:
                    logger.error(f"Batch processing error for {lead.name}: {e}")
                    return None
        
        # Process all leads
        results = await asyncio.gather(
            *[process_with_semaphore(lead) for lead in leads],
            return_exceptions=True
        )
        
        # Filter out errors
        successful_results = [r for r in results if r is not None and not isinstance(r, Exception)]
        
        logger.info(f"Batch complete: {len(successful_results)}/{len(leads)} successful")
        
        return successful_results
    
    def visualize_workflow(self, output_path: str = "workflow.png") -> None:
        """Visualize the workflow graph
        
        Args:
            output_path: Path to save visualization
        """
        try:
            from langgraph.graph import draw_mermaid
            
            mermaid_code = draw_mermaid(self.workflow)
            
            logger.info(f"Workflow visualization:\n{mermaid_code}")
            
            # Save to file
            with open(output_path.replace('.png', '.mmd'), 'w') as f:
                f.write(mermaid_code)
            
            logger.info(f"Workflow diagram saved to {output_path.replace('.png', '.mmd')}")
            
        except Exception as e:
            logger.warning(f"Could not visualize workflow: {e}")