"""
Script to seed sample tickets for testing query functionality.
"""
from multi_agent_support.database.ticket_db import TicketDatabase
from multi_agent_support.config import SUPPORT_DB_PATH

def seed_tickets():
    """Seed sample tickets for testing."""
    db = TicketDatabase(SUPPORT_DB_PATH)
    
    # Sample tickets
    sample_tickets = [
        {
            "ticket_number": "650932",
            "user_id": "user_test",
            "message": "Sample ticket for testing",
            "category": "negative_feedback",
            "status": "resolved"
        },
        {
            "ticket_number": "123456",
            "user_id": "user_test",
            "message": "Another sample ticket",
            "category": "query",
            "status": "unresolved"
        },
        {
            "ticket_number": "784521",
            "user_id": "user_test",
            "message": "Test ticket",
            "category": "negative_feedback",
            "status": "in_progress"
        }
    ]
    
    print("Seeding sample tickets...")
    for ticket in sample_tickets:
        success = db.create_ticket(
            ticket_number=ticket["ticket_number"],
            user_id=ticket["user_id"],
            message=ticket["message"],
            category=ticket["category"],
            status=ticket["status"]
        )
        if success:
            print(f"✓ Created ticket #{ticket['ticket_number']} with status: {ticket['status']}")
        else:
            print(f"✗ Failed to create ticket #{ticket['ticket_number']}")
    
    print("\nSample tickets seeded successfully!")

if __name__ == "__main__":
    seed_tickets()

