"""
Streamlit Dashboard for Multi-Agent Customer Support System
"""
import streamlit as st
import sys
import os
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dotenv import load_dotenv

# Add project root to path so package imports work when running from inside the
# `multi_agent_support` directory.
current_dir = os.path.dirname(os.path.abspath(__file__))
repo_root = os.path.dirname(current_dir)

for path in (repo_root, current_dir):
    if path not in sys.path:
        sys.path.insert(0, path)

load_dotenv()

from multi_agent_support.supervisor_enhanced import MultiAgentSupervisorEnhanced
from multi_agent_support.config import COHERE_API_KEY, LLM_MODEL, TEMPERATURE, SUPPORT_DB_PATH
from multi_agent_support.agent_logging.agent_logger import AgentLogger
from multi_agent_support.evaluation.metrics import EvaluationMetrics

# Page configuration
st.set_page_config(
    page_title="Multi-Agent Customer Support Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'supervisor' not in st.session_state:
    if COHERE_API_KEY:
        with st.spinner("Initializing Multi-Agent System..."):
            st.session_state.supervisor = MultiAgentSupervisorEnhanced(
                enable_logging=True,
                enable_evaluation=True
            )
        st.session_state.initialized = True
    else:
        st.session_state.initialized = False
        st.error("⚠️ COHERE_API_KEY not found. Please set it in your .env file.")

if 'interaction_history' not in st.session_state:
    st.session_state.interaction_history = []

# Sidebar
with st.sidebar:
    st.title("🤖 Multi-Agent Support")
    st.markdown("---")
    
    if st.session_state.initialized:
        st.success("✅ System Ready")
        
        # System info
        st.markdown("### System Info")
        st.info(f"**Model:** {LLM_MODEL}\n\n**Temperature:** {TEMPERATURE}")
        
        # Quick stats
        if st.session_state.supervisor:
            metrics = st.session_state.supervisor.get_metrics_summary()
            if metrics:
                st.markdown("### Quick Stats")
                st.metric("Classification Accuracy", f"{metrics.get('classification_accuracy', 0):.1f}%")
                st.metric("Avg Quality Score", f"{metrics.get('average_quality_score', 0):.2f}")
                st.metric("Routing Success", f"{metrics.get('routing_success_rate', 0):.1f}%")
    else:
        st.error("❌ System Not Initialized")

# Main content
st.title("🎯 Multi-Agent Customer Support Dashboard")
st.markdown("---")

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "💬 Chat Interface",
    "📊 Analytics & Metrics",
    "📝 Logs & Debugging",
    "🧪 Test Scenarios",
    "📈 Evaluation"
])

# Tab 1: Chat Interface
with tab1:
    st.header("💬 Interactive Chat Interface")
    
    if not st.session_state.initialized:
        st.warning("Please configure COHERE_API_KEY to use the chat interface.")
    else:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            user_message = st.text_area(
                "Enter your message:",
                height=100,
                placeholder="e.g., 'Thanks for resolving my issue!' or 'My card hasn't arrived' or 'What's the status of ticket 650932?'"
            )
            
            customer_name = st.text_input("Customer Name (optional):", value="")
        
        with col2:
            user_id = st.text_input("User ID:", value="user_001")
            st.markdown("---")
            submit_button = st.button("🚀 Process Message", type="primary", use_container_width=True)
        
        if submit_button and user_message:
            with st.spinner("Processing your message..."):
                try:
                    result = st.session_state.supervisor.process_message(
                        user_id=user_id,
                        message=user_message,
                        customer_name=customer_name
                    )
                    
                    # Store in history
                    interaction = {
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "user_id": user_id,
                        "message": user_message,
                        "response": result["response"],
                        "classification": result["classification"],
                        "ticket_number": result.get("ticket_number"),
                        "interaction_id": result.get("interaction_id")
                    }
                    st.session_state.interaction_history.append(interaction)
                    
                    # Display results
                    st.success("✅ Message Processed Successfully!")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("### 📨 Response")
                        st.info(result["response"])
                    
                    with col2:
                        st.markdown("### 📊 Classification")
                        classification = result["classification"]
                        category = classification.get("category", "unknown")
                        confidence = classification.get("confidence", 0.0)
                        
                        st.metric("Category", category.replace("_", " ").title())
                        st.metric("Confidence", f"{confidence:.2%}")
                        
                        with st.expander("View Reasoning"):
                            st.write(classification.get("reasoning", "No reasoning provided"))
                    
                    if result.get("ticket_number"):
                        st.markdown("### 🎫 Ticket Information")
                        st.success(f"**Ticket Number:** #{result['ticket_number']}")
                    
                    # User feedback
                    st.markdown("---")
                    st.markdown("### 💭 Feedback")
                    feedback_col1, feedback_col2 = st.columns([3, 1])
                    
                    with feedback_col1:
                        feedback_text = st.text_input("Your feedback (optional):", key=f"feedback_{result.get('interaction_id')}")
                    
                    with feedback_col2:
                        rating = st.slider("Rating", 1, 5, 3, key=f"rating_{result.get('interaction_id')}")
                        if st.button("Submit Feedback", key=f"submit_{result.get('interaction_id')}"):
                            if st.session_state.supervisor.logger:
                                st.session_state.supervisor.logger.log_user_feedback(
                                    interaction_id=result.get("interaction_id", ""),
                                    rating=rating,
                                    feedback_text=feedback_text if feedback_text else None
                                )
                            st.success("✅ Feedback submitted!")
                
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    st.exception(e)
        
        # Recent interactions
        if st.session_state.interaction_history:
            st.markdown("---")
            st.markdown("### 📜 Recent Interactions")
            
            for i, interaction in enumerate(reversed(st.session_state.interaction_history[-5:])):
                with st.expander(f"Interaction {len(st.session_state.interaction_history) - i} - {interaction['timestamp']}"):
                    st.write(f"**User:** {interaction['user_id']}")
                    st.write(f"**Message:** {interaction['message']}")
                    st.write(f"**Response:** {interaction['response']}")
                    st.write(f"**Classification:** {interaction['classification'].get('category', 'unknown')}")
                    if interaction.get('ticket_number'):
                        st.write(f"**Ticket:** #{interaction['ticket_number']}")

# Tab 2: Analytics & Metrics
with tab2:
    st.header("📊 Analytics & Metrics")
    
    if not st.session_state.initialized:
        st.warning("System not initialized.")
    else:
        # Get statistics
        stats = st.session_state.supervisor.get_agent_statistics()
        metrics = st.session_state.supervisor.get_metrics_summary()
        
        # Key Metrics
        st.subheader("🎯 Key Performance Indicators")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Classification Accuracy",
                f"{metrics.get('classification_accuracy', 0):.1f}%",
                delta=f"{metrics.get('total_classifications', 0)} total"
            )
        
        with col2:
            st.metric(
                "Avg Quality Score",
                f"{metrics.get('average_quality_score', 0):.2f}",
                delta=f"{metrics.get('total_responses', 0)} responses"
            )
        
        with col3:
            st.metric(
                "Routing Success Rate",
                f"{metrics.get('routing_success_rate', 0):.1f}%",
                delta=f"{metrics.get('total_routings', 0)} routings"
            )
        
        with col4:
            st.metric(
                "Ticket Creation Rate",
                f"{metrics.get('ticket_creation_success_rate', 0):.1f}%",
                delta=f"{metrics.get('total_tickets', 0)} tickets"
            )
        
        # Agent Performance
        if stats.get("agent_performance"):
            st.subheader("🤖 Agent Performance")
            agent_df = pd.DataFrame(stats["agent_performance"]).T
            agent_df = agent_df.reset_index()
            agent_df.columns = ["Agent", "Total", "Successful", "Success Rate"]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.dataframe(agent_df, use_container_width=True)
            
            with col2:
                fig = px.bar(
                    agent_df,
                    x="Agent",
                    y="Success Rate",
                    title="Agent Success Rates",
                    color="Success Rate",
                    color_continuous_scale="Viridis"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Classification Distribution
        if stats.get("classification_distribution"):
            st.subheader("📊 Classification Distribution")
            class_df = pd.DataFrame(
                list(stats["classification_distribution"].items()),
                columns=["Category", "Count"]
            )
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.pie(
                    class_df,
                    values="Count",
                    names="Category",
                    title="Message Classification Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.bar(
                    class_df,
                    x="Category",
                    y="Count",
                    title="Classification Counts",
                    color="Count",
                    color_continuous_scale="Blues"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Quality Metrics
        if metrics.get("average_empathy_score") or metrics.get("average_clarity_score"):
            st.subheader("✨ Response Quality Metrics")
            quality_col1, quality_col2 = st.columns(2)
            
            with quality_col1:
                st.metric("Average Empathy Score", f"{metrics.get('average_empathy_score', 0):.2f}")
            
            with quality_col2:
                st.metric("Average Clarity Score", f"{metrics.get('average_clarity_score', 0):.2f}")

# Tab 3: Logs & Debugging
with tab3:
    st.header("📝 Logs & Debugging View")
    
    if not st.session_state.initialized:
        st.warning("System not initialized.")
    else:
        # Get logs
        logs = st.session_state.supervisor.get_logs(limit=100)
        
        if logs:
            st.subheader("📋 Interaction Logs")
            
            # Filter options
            col1, col2, col3 = st.columns(3)
            with col1:
                filter_user = st.text_input("Filter by User ID:", "")
            with col2:
                filter_agent = st.selectbox(
                    "Filter by Agent:",
                    ["All"] + list(set(log.get("routed_agent", "") for log in logs))
                )
            with col3:
                filter_success = st.selectbox("Filter by Success:", ["All", "Success", "Failure"])
            
            # Filter logs
            filtered_logs = logs
            if filter_user:
                filtered_logs = [log for log in filtered_logs if filter_user.lower() in log.get("user_id", "").lower()]
            if filter_agent != "All":
                filtered_logs = [log for log in filtered_logs if log.get("routed_agent") == filter_agent]
            if filter_success == "Success":
                filtered_logs = [log for log in filtered_logs if log.get("success", False)]
            elif filter_success == "Failure":
                filtered_logs = [log for log in filtered_logs if not log.get("success", True)]
            
            # Display logs
            for log in filtered_logs[:20]:  # Show last 20
                with st.expander(f"Interaction {log.get('interaction_id', 'N/A')} - {log.get('timestamp', 'N/A')}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**User ID:** {log.get('user_id', 'N/A')}")
                        st.write(f"**Message:** {log.get('user_message', 'N/A')}")
                        st.write(f"**Routed Agent:** {log.get('routed_agent', 'N/A')}")
                    
                    with col2:
                        classification = log.get('classification', {})
                        if isinstance(classification, str):
                            import json
                            classification = json.loads(classification)
                        st.write(f"**Classification:** {classification.get('category', 'N/A')}")
                        st.write(f"**Confidence:** {classification.get('confidence', 0):.2%}")
                        st.write(f"**Success:** {'✅' if log.get('success') else '❌'}")
                        if log.get('ticket_number'):
                            st.write(f"**Ticket:** #{log.get('ticket_number')}")
                    
                    st.write(f"**Response:** {log.get('response', 'N/A')}")
                    
                    # Prompt traces
                    if st.session_state.supervisor.logger:
                        traces = st.session_state.supervisor.logger.get_prompt_traces(
                            log.get('interaction_id', '')
                        )
                        if traces:
                            with st.expander("🔍 View Prompt Traces"):
                                for trace in traces:
                                    st.write(f"**Agent:** {trace.get('agent_name')}")
                                    st.write(f"**Prompt Type:** {trace.get('prompt_type')}")
                                    st.code(trace.get('prompt_content', ''), language='text')
                                    st.write("**Model Response:**")
                                    st.code(trace.get('model_response', ''), language='text')
                                    st.markdown("---")
        else:
            st.info("No logs available yet. Start using the chat interface to generate logs.")

# Tab 4: Test Scenarios
with tab4:
    st.header("🧪 Test Scenarios")
    
    if not st.session_state.initialized:
        st.warning("System not initialized.")
    else:
        # Predefined test cases
        test_scenarios = {
            "Positive Feedback": [
                "Thanks for sorting out my net banking login issue.",
                "Great service! I'm very happy with the resolution.",
                "Thank you for the quick response yesterday!"
            ],
            "Negative Feedback": [
                "My debit card replacement still hasn't arrived.",
                "This is terrible. I want a refund immediately!",
                "The app keeps crashing. This is so frustrating!"
            ],
            "Query": [
                "Could you check the status of ticket 650932?",
                "What's the status of ticket 123456?",
                "How do I reset my password?"
            ]
        }
        
        selected_category = st.selectbox("Select Test Category:", list(test_scenarios.keys()))
        
        st.markdown("### Test Cases")
        for i, test_message in enumerate(test_scenarios[selected_category]):
            with st.expander(f"Test Case {i+1}: {test_message[:50]}..."):
                if st.button(f"Run Test {i+1}", key=f"test_{selected_category}_{i}"):
                    with st.spinner("Running test..."):
                        try:
                            result = st.session_state.supervisor.process_message(
                                user_id=f"test_user_{i}",
                                message=test_message,
                                customer_name="Test User"
                            )
                            
                            st.success("✅ Test Completed")
                            st.write("**Response:**", result["response"])
                            st.write("**Classification:**", result["classification"].get("category"))
                            st.write("**Confidence:**", f"{result['classification'].get('confidence', 0):.2%}")
                            if result.get("ticket_number"):
                                st.write("**Ticket:**", f"#{result['ticket_number']}")
                        except Exception as e:
                            st.error(f"❌ Test failed: {str(e)}")
        
        # Batch testing
        st.markdown("---")
        st.subheader("📦 Batch Testing")
        
        if st.button("Run All Test Scenarios"):
            results = []
            with st.spinner("Running batch tests..."):
                for category, messages in test_scenarios.items():
                    for msg in messages:
                        try:
                            result = st.session_state.supervisor.process_message(
                                user_id="batch_test",
                                message=msg,
                                customer_name="Batch Test"
                            )
                            results.append({
                                "Category": category,
                                "Message": msg,
                                "Expected": category.lower().replace(" ", "_"),
                                "Actual": result["classification"].get("category"),
                                "Match": category.lower().replace(" ", "_") == result["classification"].get("category"),
                                "Confidence": result["classification"].get("confidence", 0)
                            })
                        except Exception as e:
                            results.append({
                                "Category": category,
                                "Message": msg,
                                "Expected": category.lower().replace(" ", "_"),
                                "Actual": "ERROR",
                                "Match": False,
                                "Confidence": 0
                            })
            
            if results:
                results_df = pd.DataFrame(results)
                st.dataframe(results_df, use_container_width=True)
                
                # Summary
                total = len(results_df)
                correct = results_df["Match"].sum()
                accuracy = (correct / total * 100) if total > 0 else 0
                
                st.metric("Batch Test Accuracy", f"{accuracy:.1f}%", f"{correct}/{total} correct")

# Tab 5: Evaluation
with tab5:
    st.header("📈 Model Evaluation")
    
    if not st.session_state.initialized:
        st.warning("System not initialized.")
    else:
        metrics = st.session_state.supervisor.get_metrics_summary()
        
        if metrics:
            st.subheader("📊 Evaluation Metrics Summary")
            
            # Overall scores
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Classification Accuracy", f"{metrics.get('classification_accuracy', 0):.1f}%")
            with col2:
                st.metric("Average Quality Score", f"{metrics.get('average_quality_score', 0):.2f}")
            with col3:
                st.metric("Average Empathy Score", f"{metrics.get('average_empathy_score', 0):.2f}")
            
            # Detailed metrics
            st.subheader("📋 Detailed Metrics")
            metrics_df = pd.DataFrame([metrics])
            st.dataframe(metrics_df.T, use_container_width=True)
            
            # Export metrics
            if st.button("📥 Export Metrics"):
                metrics_json = st.session_state.supervisor.metrics.export_metrics if hasattr(st.session_state.supervisor.metrics, 'export_metrics') else None
                if metrics_json:
                    st.download_button(
                        label="Download Metrics JSON",
                        data=str(metrics),
                        file_name=f"metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
        else:
            st.info("No evaluation metrics available yet. Process some messages to generate metrics.")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>Multi-Agent Customer Support System | Built with LangGraph & Streamlit</div>",
    unsafe_allow_html=True
)

