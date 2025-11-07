"""
Example usage of the multi-agent customer support chatbot.
"""
import os
from dotenv import load_dotenv
from multi_agent_support.supervisor import MultiAgentSupervisor
from multi_agent_support.config import LLM_MODEL, TEMPERATURE, SUPPORT_DB_PATH

# Load environment variables
load_dotenv()

def example_queries():
    """Run example queries through the system."""
    
    # Initialize supervisor
    print("Initializing Multi-Agent Customer Support System...\n")
    supervisor = MultiAgentSupervisor(
        llm_model=LLM_MODEL,
        temperature=TEMPERATURE,
        db_path=SUPPORT_DB_PATH
    )
    
    # Example messages matching the use cases
    examples = [
        {
            "user_id": "user_001",
            "message": "Thanks for sorting out my net banking login issue.",
            "customer_name": "John"
        },
        {
            "user_id": "user_002",
            "message": "My debit card replacement still hasn't arrived.",
            "customer_name": "Sarah"
        },
        {
            "user_id": "user_003",
            "message": "Could you check the status of ticket 650932?",
            "customer_name": "Mike"
        },
        {
            "user_id": "user_004",
            "message": "Thanks for resolving my credit card issue.",
            "customer_name": "Emma"
        },
        {
            "user_id": "user_005",
            "message": "What's the status of ticket 123456?",
            "customer_name": "David"
        }
    ]
    
    print("=" * 80)
    print("Running Example Queries")
    print("=" * 80)
    print()
    
    for i, example in enumerate(examples, 1):
        print(f"\n{'='*80}")
        print(f"Example {i}:")
        print(f"User ID: {example['user_id']}")
        print(f"Message: {example['message']}")
        print(f"{'='*80}")
        
        try:
            result = supervisor.process_message(
                example['user_id'], 
                example['message'],
                example.get('customer_name', '')
            )
            
            print(f"\n🤖 Response:")
            print(f"   {result['response']}")
            print(f"\n📊 Classification:")
            print(f"   Category: {result['classification']['category']}")
            print(f"   Confidence: {result['classification']['confidence']:.2f}")
            print(f"   Reasoning: {result['classification']['reasoning']}")
            
            if result.get('ticket_number'):
                print(f"\n🎫 Ticket Number:")
                print(f"   #{result['ticket_number']}")
            
            print()
            
        except Exception as e:
            print(f"Error processing message: {e}\n")
    
    print("=" * 80)
    print("Examples completed!")
    print("=" * 80)

if __name__ == "__main__":
    example_queries()

