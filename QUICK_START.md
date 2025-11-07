# Quick Start Guide

## Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Set up environment**:
```bash
# Create .env file
cp .env.example .env

# Edit .env and add your Cohere API key
COHERE_API_KEY=your_key_here
```

## Running the System

### Option 1: Interactive Chatbot
```bash
python run_chatbot.py
```

### Option 2: Example Queries
```bash
python example_usage.py
```

### Option 3: Programmatic Usage
```python
from multi_agent_support.supervisor import MultiAgentSupervisor

supervisor = MultiAgentSupervisor()
result = supervisor.process_message("user_001", "I need help with my account")
print(result["response"])
```

## System Flow

1. **User sends message** → Classifier Agent categorizes it
2. **Sentiment Agent** analyzes emotions and sentiment
3. **Response Agent** generates personalized response
4. **Ticket Agent** creates/updates ticket if needed
5. **System returns** response with classification, sentiment, and ticket ID

## Features

- ✅ Automatic message classification (feedback vs query)
- ✅ Sentiment analysis with emotion detection
- ✅ Personalized, empathetic responses
- ✅ Automatic ticket tracking
- ✅ SQLite database for ticket persistence

