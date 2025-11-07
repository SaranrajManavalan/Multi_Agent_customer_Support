# Multi-Agent Customer Support Chatbot

A sophisticated multi-agent AI assistant built with LangGraph that handles customer support through intelligent classification, sentiment analysis, personalized responses, and ticket tracking.

## Features

- **Message Classification**: Automatically classifies incoming messages into:
  - Positive Feedback
  - Negative Feedback  
  - Query
- **Feedback Handler**: 
  - Positive: Generates warm, personalized thank-you messages
  - Negative: Creates 6-digit ticket numbers and empathetic responses
- **Query Handler**: Extracts ticket numbers and queries database for status
- **Ticket Tracking**: Automatic ticket creation with 6-digit numbers for negative feedback
- **Database Integration**: SQLite database with `support_tickets` table

## Architecture

The system uses a multi-agent architecture with the following agents:

1. **Classifier Agent**: Categorizes messages into:
   - Positive Feedback
   - Negative Feedback
   - Query
2. **Feedback Handler Agent**: 
   - Handles positive feedback with warm thank-you messages
   - Handles negative feedback by creating tickets and generating empathetic responses
3. **Query Handler Agent**: 
   - Extracts ticket numbers from messages
   - Queries database for ticket status
   - Returns formatted status responses
4. **Supervisor**: Orchestrates all agents using LangGraph state machine with conditional routing

## Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Set up environment variables**:
```bash
cp .env.example .env
# Edit .env and add your COHERE_API_KEY
```

3. **Run the example**:
```bash
python example_usage.py
```

4. **Run interactive chatbot**:
```bash
python -m multi_agent_support.main
```

## Configuration

Edit `.env` file or set environment variables:

- `COHERE_API_KEY`: Your Cohere API key (required)
- `LLM_MODEL`: Model to use (default: command-r-plus)
- `TEMPERATURE`: LLM temperature (default: 0.7)
- `SUPPORT_DB_PATH`: Path to SQLite database (default: support_tickets.db)
- `ENABLE_TICKET_TRACKING`: Enable/disable ticket tracking (default: true)

## Usage

### Basic Usage

```python
from multi_agent_support.supervisor import MultiAgentSupervisor

# Initialize supervisor
supervisor = MultiAgentSupervisor()

# Process a message
result = supervisor.process_message(
    user_id="user_001",
    message="I need help with my account",
    customer_name="John"  # Optional
)

print(result["response"])
print(result["classification"])
print(result.get("ticket_number"))  # Only present for negative feedback or queries
```

### Example Output

**Example 1: Positive Feedback**
```
Message: "Thanks for sorting out my net banking login issue."
Response: "Thank you for your kind words, John! We're delighted to assist you."
Classification: positive_feedback
```

**Example 2: Negative Feedback**
```
Message: "My debit card replacement still hasn't arrived."
Response: "We apologize for the inconvenience. A new ticket #784521 has been generated, and our team will follow up shortly."
Classification: negative_feedback
Ticket Number: 784521
```

**Example 3: Query**
```
Message: "Could you check the status of ticket 650932?"
Response: "Your ticket #650932 is currently marked as: Resolved."
Classification: query
```

## Project Structure

```
multi_agent_support/
├── __init__.py
├── config.py                 # Configuration settings
├── supervisor.py             # Main orchestrator using LangGraph
├── main.py                   # Interactive CLI application
├── agents/
│   ├── __init__.py
│   ├── classifier_agent.py  # Message classification
│   ├── sentiment_agent.py   # Sentiment analysis
│   ├── response_agent.py    # Response generation
│   └── ticket_agent.py      # Ticket management
├── database/
│   ├── __init__.py
│   └── ticket_db.py         # Database operations
└── utils/
    └── __init__.py
```

## Database Schema

Tickets are stored in the `support_tickets` table with the following structure:

- `ticket_number`: 6-digit unique ticket identifier (PRIMARY KEY)
- `user_id`: User identifier
- `message`: Original user message
- `category`: Message category (positive_feedback, negative_feedback, query)
- `status`: Ticket status (unresolved, resolved, in_progress, etc.)
- `response`: Generated response
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp
- `metadata`: Additional JSON metadata

## Seeding Sample Tickets

To test query functionality, you can seed sample tickets:

```bash
python seed_sample_tickets.py
```

This creates sample tickets including ticket #650932 (status: resolved) for testing.

## Requirements

- Python 3.8+
- Cohere API key
- See `requirements.txt` for full dependency list

## License

MIT License

