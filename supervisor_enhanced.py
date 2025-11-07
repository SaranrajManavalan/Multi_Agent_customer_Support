"""
Enhanced Supervisor with logging and evaluation integration.
"""
import uuid
from typing import TypedDict, Annotated, Literal, Optional
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage

from .agents.classifier_agent import ClassifierAgent
from .agents.feedback_handler_agent import FeedbackHandlerAgent
from .agents.query_handler_agent import QueryHandlerAgent
from .database.ticket_db import TicketDatabase
from .agent_logging.agent_logger import AgentLogger
from .evaluation.metrics import EvaluationMetrics
from .evaluation.evaluator import ResponseEvaluator
from .config import LLM_MODEL, TEMPERATURE, SUPPORT_DB_PATH, ENABLE_TICKET_TRACKING

class AgentState(TypedDict):
    """State structure for the multi-agent system."""
    messages: Annotated[list, add_messages]
    user_id: str
    user_message: str
    classification: dict
    response: str
    ticket_number: str | None
    customer_name: str
    interaction_id: str  # For logging

class MultiAgentSupervisorEnhanced:
    """Enhanced supervisor with logging and evaluation."""
    
    def __init__(
        self,
        llm_model: str = LLM_MODEL,
        temperature: float = TEMPERATURE,
        db_path: str = SUPPORT_DB_PATH,
        enable_logging: bool = True,
        enable_evaluation: bool = True
    ):
        # Initialize all agents
        self.classifier = ClassifierAgent(llm_model, temperature=0.3)
        self.feedback_handler = FeedbackHandlerAgent(llm_model, temperature)
        self.query_handler = QueryHandlerAgent(llm_model, temperature=0.3)
        self.db = TicketDatabase(db_path)
        
        # Initialize logging and evaluation
        self.enable_logging = enable_logging
        self.enable_evaluation = enable_evaluation
        
        if enable_logging:
            self.logger = AgentLogger(db_path="agent_logs.db")
        else:
            self.logger = None
        
        if enable_evaluation:
            self.metrics = EvaluationMetrics()
            self.evaluator = ResponseEvaluator(llm_model, temperature=0.3)
        else:
            self.metrics = None
            self.evaluator = None
        
        # Build the graph
        self.graph = self._build_graph()
        self.app = self.graph.compile()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state graph."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("classify", self._classify_node)
        workflow.add_node("handle_positive_feedback", self._handle_positive_feedback_node)
        workflow.add_node("handle_negative_feedback", self._handle_negative_feedback_node)
        workflow.add_node("handle_query", self._handle_query_node)
        
        # Define the flow
        workflow.set_entry_point("classify")
        
        # Route based on classification
        workflow.add_conditional_edges(
            "classify",
            self._route_by_classification,
            {
                "positive_feedback": "handle_positive_feedback",
                "negative_feedback": "handle_negative_feedback",
                "query": "handle_query"
            }
        )
        
        # All handlers end the workflow
        workflow.add_edge("handle_positive_feedback", END)
        workflow.add_edge("handle_negative_feedback", END)
        workflow.add_edge("handle_query", END)
        
        return workflow
    
    def _classify_node(self, state: AgentState) -> AgentState:
        """Classify the user message."""
        classification = self.classifier.classify(state["user_message"])
        state["classification"] = {
            "category": classification["category"],
            "confidence": classification["confidence"],
            "reasoning": classification["reasoning"]
        }
        
        # Log classification
        if self.logger:
            self.logger.log_classification(
                interaction_id=state["interaction_id"],
                message=state["user_message"],
                category=classification["category"],
                confidence=classification["confidence"],
                reasoning=classification["reasoning"]
            )
        
        return state
    
    def _route_by_classification(self, state: AgentState) -> Literal["positive_feedback", "negative_feedback", "query"]:
        """Route to appropriate handler based on classification."""
        category = state["classification"].get("category", "query")
        
        # Log routing
        if self.logger:
            self.logger.log_agent_performance(
                agent_name="router",
                metric_type="routing_decision",
                metric_value=1.0 if category in ["positive_feedback", "negative_feedback", "query"] else 0.0
            )
        
        return category
    
    def _handle_positive_feedback_node(self, state: AgentState) -> AgentState:
        """Handle positive feedback."""
        context = {
            "message": state["user_message"],
            "category": "positive_feedback",
            "user_id": state["user_id"],
            "customer_name": state.get("customer_name", "")
        }
        
        response = self.feedback_handler.generate_positive_response(context)
        state["response"] = response
        
        # Add response to messages
        state["messages"].append(AIMessage(content=response))
        
        # Log interaction
        if self.logger:
            self.logger.log_interaction(
                interaction_id=state["interaction_id"],
                user_id=state["user_id"],
                user_message=state["user_message"],
                classification=state["classification"],
                routed_agent="feedback_handler_positive",
                response=response,
                success=True
            )
        
        # Evaluate response
        if self.evaluator:
            quality = self.evaluator.evaluate_quality(
                state["user_message"],
                response,
                "positive_feedback"
            )
            empathy = self.evaluator.evaluate_empathy(
                state["user_message"],
                response,
                "positive_feedback"
            )
            clarity = self.evaluator.evaluate_clarity(response)
            
            self.metrics.record_response_quality(
                response, "positive_feedback", quality["overall_score"], quality
            )
            self.metrics.record_empathy_score(response, "positive_feedback", empathy["empathy_score"])
            self.metrics.record_clarity_score(response, clarity["clarity_score"])
        
        return state
    
    def _handle_negative_feedback_node(self, state: AgentState) -> AgentState:
        """Handle negative feedback - create ticket and generate response."""
        # Generate 6-digit ticket number
        ticket_number = self.feedback_handler.generate_ticket_number()
        
        # Create ticket in database
        ticket_success = False
        if ENABLE_TICKET_TRACKING:
            try:
                success = self.db.create_ticket(
                    ticket_number=ticket_number,
                    user_id=state["user_id"],
                    message=state["user_message"],
                    category="negative_feedback",
                    status="unresolved"
                )
                ticket_success = success
                
                # Log ticket action
                if self.logger:
                    self.logger.log_ticket_action(
                        interaction_id=state["interaction_id"],
                        ticket_number=ticket_number,
                        action_type="create",
                        status_before=None,
                        status_after="unresolved",
                        success=success
                    )
            except Exception as e:
                print(f"Error creating ticket: {e}")
                if self.logger:
                    self.logger.log_ticket_action(
                        interaction_id=state["interaction_id"],
                        ticket_number=ticket_number,
                        action_type="create",
                        status_before=None,
                        status_after=None,
                        success=False,
                        error_message=str(e)
                    )
        
        # Generate response with ticket number
        context = {
            "message": state["user_message"],
            "category": "negative_feedback",
            "user_id": state["user_id"],
            "customer_name": state.get("customer_name", "")
        }
        
        response = self.feedback_handler.generate_negative_response(context, ticket_number)
        state["response"] = response
        state["ticket_number"] = ticket_number
        
        # Add response to messages
        state["messages"].append(AIMessage(content=response))
        
        # Log interaction
        if self.logger:
            self.logger.log_interaction(
                interaction_id=state["interaction_id"],
                user_id=state["user_id"],
                user_message=state["user_message"],
                classification=state["classification"],
                routed_agent="feedback_handler_negative",
                response=response,
                ticket_number=ticket_number,
                success=ticket_success
            )
        
        # Record metrics
        if self.metrics:
            self.metrics.record_ticket_creation(ticket_number, ticket_success)
        
        # Evaluate response
        if self.evaluator:
            quality = self.evaluator.evaluate_quality(
                state["user_message"],
                response,
                "negative_feedback"
            )
            empathy = self.evaluator.evaluate_empathy(
                state["user_message"],
                response,
                "negative_feedback"
            )
            clarity = self.evaluator.evaluate_clarity(response)
            
            self.metrics.record_response_quality(
                response, "negative_feedback", quality["overall_score"], quality
            )
            self.metrics.record_empathy_score(response, "negative_feedback", empathy["empathy_score"])
            self.metrics.record_clarity_score(response, clarity["clarity_score"])
        
        return state
    
    def _handle_query_node(self, state: AgentState) -> AgentState:
        """Handle query - extract ticket number and query database."""
        # Extract ticket number from message
        ticket_number = self.query_handler.extract_ticket_number(state["user_message"])
        
        if ticket_number:
            # Query database for ticket status
            ticket = None
            status = "not_found"
            if ENABLE_TICKET_TRACKING:
                ticket = self.db.get_ticket_by_number(ticket_number)
                if ticket:
                    status = ticket.get("status", "unknown")
                    response = self.query_handler.format_status_response(ticket_number, status)
                    
                    # Log ticket query
                    if self.logger:
                        self.logger.log_ticket_action(
                            interaction_id=state["interaction_id"],
                            ticket_number=ticket_number,
                            action_type="query",
                            status_before=status,
                            status_after=status,
                            success=True
                        )
                else:
                    response = f"Ticket #{ticket_number} not found in our system. Please verify the ticket number."
            else:
                response = f"Ticket tracking is disabled. Ticket #{ticket_number} status cannot be retrieved."
        else:
            # General query (no ticket number found)
            response = self.query_handler.handle_general_query(state["user_message"])
        
        state["response"] = response
        state["ticket_number"] = ticket_number
        
        # Add response to messages
        state["messages"].append(AIMessage(content=response))
        
        # Log interaction
        if self.logger:
            self.logger.log_interaction(
                interaction_id=state["interaction_id"],
                user_id=state["user_id"],
                user_message=state["user_message"],
                classification=state["classification"],
                routed_agent="query_handler",
                response=response,
                ticket_number=ticket_number,
                success=True
            )
        
        # Evaluate response
        if self.evaluator:
            quality = self.evaluator.evaluate_quality(
                state["user_message"],
                response,
                "query"
            )
            clarity = self.evaluator.evaluate_clarity(response)
            
            self.metrics.record_response_quality(
                response, "query", quality["overall_score"], quality
            )
            self.metrics.record_clarity_score(response, clarity["clarity_score"])
        
        return state
    
    def process_message(
        self,
        user_id: str,
        message: str,
        customer_name: str = ""
    ) -> dict:
        """Process a user message through the multi-agent system."""
        interaction_id = f"INT-{uuid.uuid4().hex[:8].upper()}"
        
        initial_state = {
            "messages": [HumanMessage(content=message)],
            "user_id": user_id,
            "user_message": message,
            "classification": {},
            "response": "",
            "ticket_number": None,
            "customer_name": customer_name,
            "interaction_id": interaction_id
        }
        
        # Run the graph
        final_state = self.app.invoke(initial_state)
        
        return {
            "interaction_id": interaction_id,
            "response": final_state["response"],
            "classification": final_state["classification"],
            "ticket_number": final_state.get("ticket_number"),
            "user_id": user_id
        }
    
    def get_metrics_summary(self) -> dict:
        """Get evaluation metrics summary."""
        if self.metrics:
            return self.metrics.get_summary()
        return {}
    
    def get_logs(self, limit: int = 50, user_id: Optional[str] = None) -> list:
        """Get interaction logs."""
        if self.logger:
            return self.logger.get_interactions(limit=limit, user_id=user_id)
        return []
    
    def get_agent_statistics(self) -> dict:
        """Get agent performance statistics."""
        if self.logger:
            return self.logger.get_agent_statistics()
        return {}

