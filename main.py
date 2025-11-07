"""
Main application file for the multi-agent customer support chatbot.
"""
import os
from .supervisor import MultiAgentSupervisor
from .config import COHERE_API_KEY, LLM_MODEL, TEMPERATURE, SUPPORT_DB_PATH

def main():
    """Main function to run the customer support chatbot."""
    
    # Check for API key
    if not COHERE_API_KEY:
        print("Warning: COHERE_API_KEY not set. Please set it in your .env file or environment variables.")
        print("The system will attempt to use the default Cohere configuration.")
    
    # Initialize the supervisor
    print("Initializing Multi-Agent Customer Support System...")
    supervisor = MultiAgentSupervisor(
        llm_model=LLM_MODEL,
        temperature=TEMPERATURE,
        db_path=SUPPORT_DB_PATH
    )
    print("System initialized successfully!\n")
    
    # Example usage
    print("=" * 60)
    print("Multi-Agent Customer Support Chatbot")
    print("=" * 60)
    print("\nYou can now interact with the system.")
    print("Type 'exit' to quit.\n")
    
    # Interactive loop
    user_id = "user_001"  # In production, this would come from authentication
    
    while True:
        try:
            user_input = input("Customer: ").strip()
            
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("\nThank you for using our customer support system. Goodbye!")
                break
            
            if not user_input:
                continue
            
            # Process the message
            print("\nProcessing your message...")
            result = supervisor.process_message(user_id, user_input)
            
            # Display results
            print(f"\n{'='*60}")
            print(f"Response: {result['response']}")
            print(f"\nClassification: {result['classification']['category']}")
            print(f"Confidence: {result['classification']['confidence']:.2f}")
            if result.get('ticket_number'):
                print(f"Ticket Number: #{result['ticket_number']}")
            print(f"{'='*60}\n")
            
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"\nError: {e}\n")

if __name__ == "__main__":
    main()

