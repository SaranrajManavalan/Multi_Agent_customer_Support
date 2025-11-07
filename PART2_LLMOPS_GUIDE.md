# Part 2: LLMOps (Evaluation, Logging, and Interface Design)

This guide covers the LLMOps features including model evaluation, comprehensive logging, and the Streamlit dashboard.

## Features Overview

### 7. Model Evaluation ✅
- **QA-based Scoring**: Automated evaluation of response quality, empathy, and clarity
- **Test Case Coverage**: Predefined test scenarios for each agent role
- **Classification Accuracy**: Tracks classification correctness
- **Agent Routing Success Rate**: Monitors routing decisions

### 8. Streamlit UI Design ✅
- **Interactive Dashboard**: Real-time chat interface
- **Analytics & Metrics**: Visual performance dashboards
- **Logs & Debugging**: Complete traceability
- **Test Scenarios**: Built-in testing interface
- **Evaluation Metrics**: Comprehensive evaluation reports

### 9. Logs and Debugging View ✅
- **Prompt Traces**: Full visibility into agent prompts and responses
- **Classification Logs**: Track all classification decisions
- **Ticket Actions**: Log all ticket operations
- **Agent Performance**: Success/failure rates per agent
- **User Feedback**: Integrated feedback collection

## Installation

1. **Install additional dependencies**:
```bash
pip install -r multi_agent_support/requirements.txt
```

This will install:
- `streamlit>=1.28.0` - For the dashboard
- `plotly>=5.17.0` - For visualizations
- `pandas>=2.0.0` - For data handling

## Running the Streamlit Dashboard

### Option 1: Direct Command
```bash
streamlit run streamlit_app.py
```

### Option 2: Using the Launcher
```bash
python run_streamlit.py
```

### Option 3: From VS Code
1. Open `streamlit_app.py`
2. Right-click → "Run Python File in Terminal"
3. Or use the debugger with Streamlit configuration

The dashboard will open in your browser at `http://localhost:8501`

## Dashboard Features

### Tab 1: 💬 Chat Interface
- **User Input**: Enter messages and test the system
- **Real-time Processing**: See classification and responses instantly
- **Customer Information**: Optional customer name and user ID
- **Feedback Collection**: Rate responses and provide feedback
- **Recent Interactions**: View last 5 interactions

### Tab 2: 📊 Analytics & Metrics
- **Key Performance Indicators**:
  - Classification Accuracy
  - Average Quality Score
  - Routing Success Rate
  - Ticket Creation Rate
- **Agent Performance**: Success rates per agent
- **Classification Distribution**: Visual breakdown of message types
- **Quality Metrics**: Empathy and clarity scores

### Tab 3: 📝 Logs & Debugging
- **Interaction Logs**: Complete history of all interactions
- **Filtering Options**: Filter by user, agent, or success status
- **Prompt Traces**: View exact prompts sent to LLM and responses
- **Classification Details**: See reasoning behind classifications
- **Ticket Actions**: Track all ticket operations

### Tab 4: 🧪 Test Scenarios
- **Predefined Tests**: Test cases for each category
  - Positive Feedback examples
  - Negative Feedback examples
  - Query examples
- **Individual Testing**: Run specific test cases
- **Batch Testing**: Run all scenarios and get accuracy report

### Tab 5: 📈 Evaluation
- **Metrics Summary**: Overall evaluation scores
- **Detailed Metrics**: Breakdown of all evaluation criteria
- **Export Functionality**: Download metrics as JSON

## Evaluation System

### Metrics Tracked

1. **Classification Accuracy**
   - Compares expected vs actual classifications
   - Tracks confidence scores
   - Records reasoning

2. **Response Quality**
   - Relevance (0-1)
   - Helpfulness (0-1)
   - Professionalism (0-1)
   - Completeness (0-1)
   - Overall Score (average)

3. **Empathy Score** (0-1)
   - Evaluates emotional understanding
   - Measures warmth and personalization

4. **Clarity Score** (0-1)
   - Assesses response clarity
   - Measures conciseness

5. **Routing Success Rate**
   - Tracks correct agent routing
   - Monitors routing decisions

6. **Ticket Creation Success Rate**
   - Monitors ticket creation operations
   - Tracks errors

### Using the Evaluator

```python
from multi_agent_support.evaluation.evaluator import ResponseEvaluator

evaluator = ResponseEvaluator()

# Evaluate quality
quality = evaluator.evaluate_quality(
    customer_message="My card hasn't arrived",
    response="We apologize...",
    category="negative_feedback"
)

# Evaluate empathy
empathy = evaluator.evaluate_empathy(
    customer_message="Thanks!",
    response="Thank you...",
    category="positive_feedback"
)

# Evaluate clarity
clarity = evaluator.evaluate_clarity(response)
```

## Logging System

### Database Schema

The logging system uses SQLite with the following tables:

1. **interactions**: Main interaction log
2. **prompt_traces**: LLM prompts and responses
3. **classification_logs**: Classification decisions
4. **ticket_actions**: Ticket operations
5. **agent_performance**: Performance metrics
6. **user_feedback**: User ratings and feedback

### Using the Logger

```python
from multi_agent_support.agent_logging.agent_logger import AgentLogger

logger = AgentLogger()

# Log an interaction
logger.log_interaction(
    interaction_id="INT-12345",
    user_id="user_001",
    user_message="Thanks!",
    classification={"category": "positive_feedback"},
    routed_agent="feedback_handler_positive",
    response="Thank you...",
    success=True
)

# Log prompt trace
logger.log_prompt_trace(
    interaction_id="INT-12345",
    agent_name="classifier",
    prompt_type="classification",
    prompt_content="Classify this message...",
    model_response='{"category": "positive_feedback"}'
)

# Get statistics
stats = logger.get_agent_statistics()
```

## Enhanced Supervisor

The `MultiAgentSupervisorEnhanced` includes:
- Automatic logging of all operations
- Real-time evaluation of responses
- Metrics collection
- Error tracking

```python
from multi_agent_support.supervisor_enhanced import MultiAgentSupervisorEnhanced

supervisor = MultiAgentSupervisorEnhanced(
    enable_logging=True,
    enable_evaluation=True
)

# Process message (automatically logged and evaluated)
result = supervisor.process_message(
    user_id="user_001",
    message="Thanks for helping!",
    customer_name="John"
)

# Get metrics
metrics = supervisor.get_metrics_summary()

# Get logs
logs = supervisor.get_logs(limit=50)

# Get statistics
stats = supervisor.get_agent_statistics()
```

## Test Scenarios

### Predefined Test Cases

1. **Positive Feedback**:
   - "Thanks for sorting out my net banking login issue."
   - "Great service! I'm very happy with the resolution."
   - "Thank you for the quick response yesterday!"

2. **Negative Feedback**:
   - "My debit card replacement still hasn't arrived."
   - "This is terrible. I want a refund immediately!"
   - "The app keeps crashing. This is so frustrating!"

3. **Query**:
   - "Could you check the status of ticket 650932?"
   - "What's the status of ticket 123456?"
   - "How do I reset my password?"

### Running Tests

1. **Via Streamlit Dashboard**: Use Tab 4 (Test Scenarios)
2. **Programmatically**:
```python
test_cases = [
    {"message": "Thanks!", "expected": "positive_feedback"},
    {"message": "This is bad", "expected": "negative_feedback"},
    {"message": "Status of ticket 123456?", "expected": "query"}
]

for test in test_cases:
    result = supervisor.process_message("test_user", test["message"])
    print(f"Expected: {test['expected']}, Got: {result['classification']['category']}")
```

## User Feedback Integration

The system collects user feedback which can be used for:
- Model improvement
- Response quality enhancement
- Agent performance tuning

Feedback is stored in the `user_feedback` table and can be accessed via:
```python
# In Streamlit, feedback is collected automatically
# Programmatically:
logger.log_user_feedback(
    interaction_id="INT-12345",
    rating=5,  # 1-5 scale
    feedback_text="Great response!"
)
```

## Database Files

The system creates two SQLite databases:

1. **support_tickets.db**: Ticket storage
2. **agent_logs.db**: Logging and metrics

Both are created automatically on first run.

## Troubleshooting

### Streamlit not starting
- Check that all dependencies are installed: `pip install streamlit plotly pandas`
- Verify COHERE_API_KEY is set in `.env`
- Check port 8501 is not in use

### No metrics showing
- Process some messages first to generate metrics
- Check that `enable_evaluation=True` in supervisor initialization

### Logs not appearing
- Verify `enable_logging=True` in supervisor initialization
- Check that `agent_logs.db` is being created
- Ensure write permissions in the directory

## Next Steps

1. **Run the dashboard**: `streamlit run streamlit_app.py`
2. **Test with sample messages**: Use the chat interface
3. **Review metrics**: Check the Analytics tab
4. **Examine logs**: Use the Logs & Debugging tab
5. **Run test scenarios**: Use the Test Scenarios tab

## Integration with Part 1

The enhanced supervisor (`MultiAgentSupervisorEnhanced`) is a drop-in replacement for the original supervisor. It adds:
- Automatic logging
- Real-time evaluation
- Metrics collection

All existing functionality remains the same, with added observability.

