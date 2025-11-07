"""
Configuration file for the multi-agent customer support system.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
COHERE_API_KEY = os.getenv("COHERE_API_KEY", "")

# Database Configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://user:password@localhost:5432/support_db"
)

# Model Configuration
LLM_MODEL = os.getenv("LLM_MODEL", "command-r-plus")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))

# Agent Configuration
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "10"))
ENABLE_TICKET_TRACKING = os.getenv("ENABLE_TICKET_TRACKING", "true").lower() == "true"

# Support Database Configuration
SUPPORT_DB_PATH = os.getenv("SUPPORT_DB_PATH", "support_tickets.db")

