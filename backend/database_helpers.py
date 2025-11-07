"""
Helper functions for database-aware email response generation
"""

import json
import ollama
from database import get_db


def explain_database():
    """
    Provide a brief explanation of the database schema for the LLM.

    Returns:
        str: Description of the database structure and available information
    """
    return """DATABASE SCHEMA INFORMATION:

We have an 'orders' database table that contains information about client orders. Here are the available fields:

ORDER FIELDS:
- id: Unique order identifier (integer)
- deliverydate: Expected delivery date (YYYY-MM-DD format)
- status: Current order status (e.g., "pending", "in_production", "completed", "shipped")
- cost: Order cost in dollars (float)
- x, y, z: Product dimensions in inches (float values - length, width, height)
- client_name: Name of the client/customer (string)
- decedent_first_name: First name of the decedent (string)
- decedent_last_name: Last name of the decedent (string)
- production_notes: Internal notes about production details (string, may be empty)
- general_notes: General notes about the order (string, may be empty)
- client_uploads: Array of image URLs uploaded by the client (array of strings, may be empty)
- client_approval: Whether client has approved the design (boolean)
- taxable: Whether the order is taxable (boolean)
- created_at: When the order was created (timestamp)
- updated_at: When the order was last updated (timestamp)

SEARCHABLE FIELDS:
You can search orders by:
- status: Filter by order status
- client_name: Filter by client name (exact match)
- deliverydate: Filter by delivery date (exact match)

Use this information to determine what data you need from the database to respond to client emails."""


def extract_database_query_info(email_text, model_name='llama3.2:3b'):
    """
    Use LLM to determine what database information is needed to respond to the email.

    Args:
        email_text: The incoming email text
        model_name: The Ollama model to use

    Returns:
        dict: Contains 'needs_database' (bool), 'search_criteria' (dict), and 'reasoning' (str)
    """
    prompt = f"""{explain_database()}

Now analyze the following email and determine what information from the database is needed to provide a helpful response.

EMAIL:
{email_text}

Respond in JSON format with the following structure:
{{
    "needs_database": true/false,
    "search_criteria": {{
        "client_name": "exact name if mentioned or null",
        "status": "status value if relevant or null",
        "deliverydate": "YYYY-MM-DD if mentioned or null",
        "order_id": "id number if mentioned or null"
    }},
    "reasoning": "brief explanation of why you need this data"
}}

Important:
- Extract client names, dates, or order IDs mentioned in the email
- Return ONLY valid JSON, no other text"""

    try:
        response = ollama.generate(
            model=model_name,
            prompt=prompt,
            options={
                'temperature': 0.3,
                'num_predict': 300
            }
        )

        # Try to parse JSON from response
        response_text = response['response'].strip()

        # Remove markdown code blocks if present
        if '```json' in response_text:
            response_text = response_text.split('```json')[1].split('```')[0].strip()
        elif '```' in response_text:
            response_text = response_text.split('```')[1].split('```')[0].strip()

        result = json.loads(response_text)

        # Ensure required keys exist
        if 'needs_database' not in result:
            result['needs_database'] = False
        if 'search_criteria' not in result:
            result['search_criteria'] = {}
        if 'reasoning' not in result:
            result['reasoning'] = 'No reasoning provided'

        return result

    except Exception as e:
        print(f"Error extracting database query info: {e}")
        # Default to not needing database on error
        return {
            'needs_database': False,
            'search_criteria': {},
            'reasoning': f'Error parsing response: {str(e)}'
        }


def query_database_for_email(search_criteria):
    """
    Query the database based on extracted search criteria.

    Args:
        search_criteria: Dictionary with search parameters (client_name, status, deliverydate, order_id)

    Returns:
        list: List of matching orders
    """
    db = get_db()

    # If order_id is specified, get that specific order
    if search_criteria.get('order_id'):
        try:
            order = db.get_order(int(search_criteria['order_id']))
            return [order] if order else []
        except (ValueError, TypeError):
            pass

    # Otherwise, search with available criteria
    filters = {}
    if search_criteria.get('client_name'):
        filters['client_name'] = search_criteria['client_name']
    if search_criteria.get('status'):
        filters['status'] = search_criteria['status']
    if search_criteria.get('deliverydate'):
        filters['deliverydate'] = search_criteria['deliverydate']

    if filters:
        return db.search_orders(**filters)

    # If no specific criteria, return empty list
    return []


def format_orders_for_context(orders):
    """
    Format order data into a readable context string for the LLM.

    Args:
        orders: List of order dictionaries

    Returns:
        str: Formatted order information
    """
    if not orders:
        return "No matching orders found in the database."

    context = "RELEVANT ORDER INFORMATION FROM DATABASE:\n\n"

    for i, order in enumerate(orders, 1):
        context += f"Order #{order['id']}:\n"
        context += f"  Client: {order['client_name']}\n"
        context += f"  Decedent: {order['decedent_first_name']} {order['decedent_last_name']}\n"
        context += f"  Status: {order['status']}\n"
        context += f"  Delivery Date: {order['deliverydate']}\n"
        context += f"  Cost: ${order['cost']:.2f}\n"
        context += f"  Dimensions: {order['x']}\" x {order['y']}\" x {order['z']}\"\n"
        context += f"  Client Approval: {'Yes' if order['client_approval'] else 'No'}\n"
        context += f"  Taxable: {'Yes' if order['taxable'] else 'No'}\n"

        if order.get('production_notes'):
            context += f"  Production Notes: {order['production_notes']}\n"
        if order.get('general_notes'):
            context += f"  General Notes: {order['general_notes']}\n"
        if order.get('client_uploads'):
            context += f"  Client Uploads: {len(order['client_uploads'])} file(s)\n"

        context += "\n"

    return context


def generate_database_aware_response(email_text, tone, model_name='llama3.2:3b'):
    """
    Generate an email response using database context.

    This is a multi-step process:
    1. Determine if database info is needed
    2. Query the database if needed
    3. Generate response with database context

    Args:
        email_text: The incoming email to respond to
        tone: The desired tone (affirmative, denial, thank, oppose)
        model_name: The Ollama model to use

    Returns:
        dict: Contains 'response', 'used_database', 'orders_found', and 'reasoning'
    """
    # Step 1: Determine what database info is needed
    query_info = extract_database_query_info(email_text, model_name)

    orders_context = ""
    orders_found = []

    # Step 2: Query database if needed
    if query_info['needs_database'] and query_info['search_criteria']:
        orders_found = query_database_for_email(query_info['search_criteria'])
        orders_context = format_orders_for_context(orders_found)

    # Step 3: Generate response with context
    from prompts import get_prompt

    base_prompt = get_prompt(email_text, tone)

    if orders_context:
        # Enhance prompt with database context
        enhanced_prompt = f"""{orders_context}

{base_prompt}

IMPORTANT: Use the order information provided above to give specific, accurate details in your response. Reference actual order numbers, dates, and status from the database."""
    else:
        enhanced_prompt = base_prompt

    # Generate the response
    try:
        response = ollama.generate(
            model=model_name,
            prompt=enhanced_prompt,
            options={
                'temperature': 0.7,
                'num_predict': 500
            }
        )

        return {
            'response': response['response'].strip(),
            'used_database': bool(orders_context),
            'orders_found': len(orders_found),
            'reasoning': query_info.get('reasoning', ''),
            'search_criteria': query_info.get('search_criteria', {})
        }

    except Exception as e:
        raise Exception(f"Failed to generate response: {str(e)}")
