#!/usr/bin/env python3
"""
Database initialization and testing script
"""

from database import get_db
from datetime import datetime, timedelta


def init_database():
    """Initialize the database"""
    print("Initializing database...")
    db = get_db()
    print("Database initialized successfully!")


def create_sample_orders():
    """Create some sample orders for testing"""
    db = get_db()

    sample_orders = [
        {
            'deliverydate': (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
            'status': 'pending',
            'cost': 1500.00,
            'x': 24.0,
            'y': 12.0,
            'z': 3.0,
            'client_name': 'Smith Family',
            'decedent_first_name': 'John',
            'decedent_last_name': 'Smith',
            'production_notes': 'Use oak wood, dark stain',
            'general_notes': 'Client requested expedited service',
            'client_uploads': [
                'https://example.com/uploads/image1.jpg',
                'https://example.com/uploads/image2.jpg'
            ],
            'client_approval': False,
            'taxable': True
        },
        {
            'deliverydate': (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d'),
            'status': 'in_production',
            'cost': 2200.00,
            'x': 30.0,
            'y': 18.0,
            'z': 4.0,
            'client_name': 'Johnson & Associates',
            'decedent_first_name': 'Mary',
            'decedent_last_name': 'Johnson',
            'production_notes': 'Custom engraving on lid',
            'general_notes': 'VIP client - priority handling',
            'client_uploads': [],
            'client_approval': True,
            'taxable': True
        },
        {
            'deliverydate': (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d'),
            'status': 'completed',
            'cost': 1800.00,
            'x': 26.0,
            'y': 14.0,
            'z': 3.5,
            'client_name': 'Williams Estate',
            'decedent_first_name': 'Robert',
            'decedent_last_name': 'Williams',
            'production_notes': 'Standard finish',
            'general_notes': '',
            'client_uploads': ['https://example.com/uploads/reference.jpg'],
            'client_approval': True,
            'taxable': False
        }
    ]

    print("\nCreating sample orders...")
    for order in sample_orders:
        order_id = db.create_order(order)
        print(f"Created order ID: {order_id} for {order['client_name']}")


def display_all_orders():
    """Display all orders in the database"""
    db = get_db()

    print("\n" + "=" * 80)
    print("ALL ORDERS")
    print("=" * 80)

    orders = db.get_all_orders()

    if not orders:
        print("No orders found.")
        return

    for order in orders:
        print(f"\nOrder ID: {order['id']}")
        print(f"  Client: {order['client_name']}")
        print(f"  Decedent: {order['decedent_first_name']} {order['decedent_last_name']}")
        print(f"  Status: {order['status']}")
        print(f"  Delivery Date: {order['deliverydate']}")
        print(f"  Cost: ${order['cost']:.2f}")
        print(f"  Dimensions: {order['x']} x {order['y']} x {order['z']}")
        print(f"  Client Approval: {'Yes' if order['client_approval'] else 'No'}")
        print(f"  Taxable: {'Yes' if order['taxable'] else 'No'}")
        print(f"  Uploads: {len(order['client_uploads'])} file(s)")
        if order['production_notes']:
            print(f"  Production Notes: {order['production_notes']}")
        if order['general_notes']:
            print(f"  General Notes: {order['general_notes']}")

    print("\n" + "=" * 80)


def main():
    """Main entry point"""
    print("=" * 80)
    print("ORDER DATABASE INITIALIZATION")
    print("=" * 80)

    # Initialize database
    init_database()

    # Ask if user wants sample data
    response = input("\nWould you like to create sample orders? (y/n): ").strip().lower()

    if response == 'y':
        create_sample_orders()
        display_all_orders()
    else:
        print("\nDatabase is ready. No sample data created.")

    print("\nDatabase setup complete!")


if __name__ == '__main__':
    main()
