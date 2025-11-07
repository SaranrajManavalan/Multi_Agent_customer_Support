"""
Supervisor/Orchestrator: Coordinates all agents using LangGraph.
"""
from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage

from .agents.classifier_agent import ClassifierAgent
from .agents.feedback_handler_agent import FeedbackHandlerAgent
from .agents.query_handler_agent import QueryHandlerAgent
from .database.ticket_db import TicketDatabase
from .config import LLM_MODEL, TEMPERATURE, SUPPORT_DB_PATH, ENABLE_TICKET_TRACKING

class AgentState(TypedDict):
    """State structure for the multi-agent system."""
    messages: Annotated[list, add_messages]
    user_id: str
    user_message: str
    classification: dict
    response: str
    ticket_number: str | None
    customer_name: str  # Can be extracted or defaulted

class MultiAgentSupervisor:
    """Supervisor that orchestrates all agents using LangGraph."""
    
    def __init__(
        self,
        llm_model: str = LLM_MODEL,
        temperature: float = TEMPERATURE,
        db_path: str = SUPPORT_DB_PATH
    ):
        # Initialize all agents
        self.classifier = ClassifierAgent(llm_model, temperature=0.3)
        self.feedback_handler = FeedbackHandlerAgent(llm_model, temperature)
        self.query_handler = QueryHandlerAgent(llm_model, temperature=0.3)
        self.db = TicketDatabase(db_path)
        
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
        return state
    
    def _route_by_classification(self, state: AgentState) -> Literal["positive_feedback", "negative_feedback", "query"]:
        """Route to appropriate handler based on classification."""
        category = state["classification"].get("category", "query")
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
        
        return state
    
    def _handle_negative_feedback_node(self, state: AgentState) -> AgentState:
        """Handle negative feedback - create ticket and generate response."""
        # Generate 6-digit ticket number
        ticket_number = self.feedback_handler.generate_ticket_number()
        
        # Create ticket in database
        if ENABLE_TICKET_TRACKING:
            try:
                self.db.create_ticket(
                    ticket_number=ticket_number,
                    user_id=state["user_id"],
                    message=state["user_message"],
                    category="negative_feedback",
                    status="unresolved"
                )
            except Exception as e:
                print(f"Error creating ticket: {e}")
        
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
        
        return state
    
    def _handle_query_node(self, state: AgentState) -> AgentState:
        """Handle query - extract ticket number and query database."""
        # Extract ticket number from message
        ticket_number = self.query_handler.extract_ticket_number(state["user_message"])
        
        if ticket_number:
            # Query database for ticket status
            if ENABLE_TICKET_TRACKING:
                ticket = self.db.get_ticket_by_number(ticket_number)
                if ticket:
                    status = ticket.get("status", "unknown")
                    response = self.query_handler.format_status_response(ticket_number, status)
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
        
        return state
    
    def process_message(self, user_id: str, message: str, customer_name: str = "") -> dict:
        """Process a user message through the multi-agent system."""
        initial_state = {
            "messages": [HumanMessage(content=message)],
            "user_id": user_id,
            "user_message": message,
            "classification": {},
            "response": "",
            "ticket_number": None,
            "customer_name": customer_name
        }
        
        # Run the graph
        final_state = self.app.invoke(initial_state)
        
        return {
            "response": final_state["response"],
            "classification": final_state["classification"],
            "ticket_number": final_state.get("ticket_number"),
            "user_id": user_id
        }
