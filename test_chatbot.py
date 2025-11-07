"""
Simple test script for the multi-agent customer support chatbot.
Run this from VS Code to test the system.
"""
import os
import sys
from dotenv import load_dotenv

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
load_dotenv()

from multi_agent_support.supervisor import MultiAgentSupervisor
from multi_agent_support.config import COHERE_API_KEY, LLM_MODEL, TEMPERATURE, SUPPORT_DB_PATH

def test_chatbot():
    """Test the chatbot with sample messages."""
    
    # Check for API key
    if not COHERE_API_KEY:
        print("⚠️  Warning: COHERE_API_KEY not set!")
        print("Please create a .env file in multi_agent_support/ folder with:")
        print("COHERE_API_KEY=your_key_here")
        return
    
    print("🚀 Initializing Multi-Agent Customer Support System...")
    print(f"📝 Using model: {LLM_MODEL}")
    print()
    
    try:
        supervisor = MultiAgentSupervisor(
            llm_model=LLM_MODEL,
            temperature=TEMPERATURE,
            db_path=SUPPORT_DB_PATH
        )
        print("✅ System initialized successfully!\n")
    except Exception as e:
        print(f"❌ Error initializing system: {e}")
        return
    
    # Test cases
    test_cases = [
        {
            "name": "Positive Feedback",
            "user_id": "user_001",
            "message": "Thanks for sorting out my net banking login issue.",
            "customer_name": "John"
        },
        {
            "name": "Negative Feedback",
            "user_id": "user_002",
            "message": "My debit card replacement still hasn't arrived.",
            "customer_name": "Sarah"
        },
        {
            "name": "Query - Ticket Status",
            "user_id": "user_003",
            "message": "Could you check the status of ticket 650932?",
            "customer_name": "Mike"
        }
    ]
    
    print("=" * 80)
    print("Running Test Cases")
    print("=" * 80)
    print()
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{'='*80}")
        print(f"Test {i}: {test['name']}")
        print(f"{'='*80}")
        print(f"User: {test['customer_name']} ({test['user_id']})")
        print(f"Message: {test['message']}")
        print()
        
        try:
            result = supervisor.process_message(
                test['user_id'],
                test['message'],
                test['customer_name']
            )
            
            print(f"✅ Response: {result['response']}")
            print(f"📊 Classification: {result['classification']['category']}")
            print(f"🎯 Confidence: {result['classification']['confidence']:.2f}")
            
            if result.get('ticket_number'):
                print(f"🎫 Ticket Number: #{result['ticket_number']}")
            
            print()
            
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
            print()
    
    print("=" * 80)
    print("✅ All tests completed!")
    print("=" * 80)

if __name__ == "__main__":
    test_chatbot()

