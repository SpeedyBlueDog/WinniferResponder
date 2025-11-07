from flask import Flask, request, jsonify
from flask_cors import CORS
import ollama
from prompts import get_prompt
from database import get_db
from database_helpers import generate_database_aware_response, explain_database, extract_database_query_info, query_database_for_email, format_orders_for_context
from monument_prompts import get_monument_shop_prompt

# Initialize Flask app
app = Flask(__name__)

# Enable CORS for frontend communication
CORS(app, origins=['http://localhost:8000', 'http://127.0.0.1:8000', 'http://localhost:8080', 'http://127.0.0.1:8080'])

# Constants
MAX_CHARS = 2000
VALID_TONES = ['affirmative', 'denial', 'thank', 'oppose']
MODEL_NAME = 'llama3.2:3b'

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Email Responder API is running'}), 200

# Main API endpoint for generating responses (legacy - without database)
@app.route('/api/generate-response', methods=['POST'])
def generate_response():
    """
    Generate an email response based on input text and tone.
    This endpoint does NOT use database context.

    Expected JSON payload:
    {
        "email_text": "string",
        "tone": "affirmative|denial|thank|oppose"
    }
    """
    try:
        # Parse request data
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        email_text = data.get('email_text', '').strip()
        tone = data.get('tone', '').lower()

        # Validate email_text
        if not email_text:
            return jsonify({'error': 'Email text is required'}), 400

        if len(email_text) > MAX_CHARS:
            return jsonify({'error': f'Email text exceeds maximum length of {MAX_CHARS} characters'}), 400

        # Validate tone
        if tone not in VALID_TONES:
            return jsonify({'error': f'Invalid tone. Must be one of: {", ".join(VALID_TONES)}'}), 400

        # Generate prompt based on tone
        prompt = get_prompt(email_text, tone)

        # Call Ollama API to generate response
        try:
            response = ollama.generate(
                model=MODEL_NAME,
                prompt=prompt,
                options={
                    'temperature': 0.7,
                    'num_predict': 500  # Max tokens for response
                }
            )

            generated_text = response['response'].strip()

            return jsonify({
                'response': generated_text,
                'tone': tone
            }), 200

        except ollama.ResponseError as e:
            return jsonify({'error': f'Model error: {str(e)}'}), 500

        except Exception as e:
            return jsonify({'error': f'Failed to generate response: {str(e)}'}), 503

    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500


# NEW: Database-aware email response endpoint
@app.route('/api/generate-response-with-context', methods=['POST'])
def generate_response_with_context():
    """
    Generate an email response using database context.

    This endpoint:
    1. Analyzes the email to determine if database info is needed
    2. Queries the database for relevant order information
    3. Generates a response with that context

    Expected JSON payload:
    {
        "email_text": "string",
        "tone": "affirmative|denial|thank|oppose"
    }

    Returns:
    {
        "response": "generated email response",
        "tone": "selected tone",
        "used_database": true/false,
        "orders_found": 0,
        "reasoning": "why database was/wasn't used",
        "search_criteria": {...}
    }
    """
    try:
        # Parse request data
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        email_text = data.get('email_text', '').strip()
        tone = data.get('tone', '').lower()

        # Validate email_text
        if not email_text:
            return jsonify({'error': 'Email text is required'}), 400

        if len(email_text) > MAX_CHARS:
            return jsonify({'error': f'Email text exceeds maximum length of {MAX_CHARS} characters'}), 400

        # Validate tone
        if tone not in VALID_TONES:
            return jsonify({'error': f'Invalid tone. Must be one of: {", ".join(VALID_TONES)}'}), 400

        # Generate database-aware response
        try:
            result = generate_database_aware_response(email_text, tone, MODEL_NAME)

            return jsonify({
                'response': result['response'],
                'tone': tone,
                'used_database': result['used_database'],
                'orders_found': result['orders_found'],
                'reasoning': result['reasoning'],
                'search_criteria': result['search_criteria']
            }), 200

        except ollama.ResponseError as e:
            return jsonify({'error': f'Model error: {str(e)}'}), 500

        except Exception as e:
            return jsonify({'error': f'Failed to generate response: {str(e)}'}), 503

    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500


# Database schema info endpoint
@app.route('/api/database-schema', methods=['GET'])
def get_database_schema():
    """
    Get information about the database schema.
    Useful for understanding what data is available.
    """
    try:
        return jsonify({
            'success': True,
            'schema_description': explain_database()
        }), 200

    except Exception as e:
        return jsonify({'error': f'Failed to retrieve schema info: {str(e)}'}), 500


# Monument Shop customer service endpoint
@app.route('/api/generate-monument-response', methods=['POST'])
def generate_monument_response():
    """
    Generate a customer service response for monument shop inquiries.

    This endpoint:
    1. Analyzes the customer inquiry to determine if order info is needed
    2. Queries the database for relevant order information
    3. Generates a natural, professional response using order context

    Expected JSON payload:
    {
        "email_text": "string"
    }

    Returns:
    {
        "response": "generated email response",
        "used_database": true/false,
        "orders_found": 0,
        "reasoning": "why database was/wasn't used",
        "search_criteria": {...}
    }
    """
    try:
        # Parse request data
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        email_text = data.get('email_text', '').strip()

        # Validate email_text
        if not email_text:
            return jsonify({'error': 'Customer inquiry text is required'}), 400

        if len(email_text) > MAX_CHARS:
            return jsonify({'error': f'Inquiry text exceeds maximum length of {MAX_CHARS} characters'}), 400

        # Step 1: Determine what database info is needed
        query_info = extract_database_query_info(email_text, MODEL_NAME)

        orders_context = ""
        orders_found = []

        # Step 2: Query database if needed
        if query_info['needs_database'] and query_info['search_criteria']:
            orders_found = query_database_for_email(query_info['search_criteria'])
            orders_context = format_orders_for_context(orders_found)

        # Step 3: Generate monument shop prompt with context
        prompt = get_monument_shop_prompt(email_text, orders_context)

        # Step 4: Generate the response
        try:
            response = ollama.generate(
                model=MODEL_NAME,
                prompt=prompt,
                options={
                    'temperature': 0.7,
                    'num_predict': 500
                }
            )

            return jsonify({
                'response': response['response'].strip(),
                'used_database': bool(orders_context),
                'orders_found': len(orders_found),
                'reasoning': query_info.get('reasoning', ''),
                'search_criteria': query_info.get('search_criteria', {})
            }), 200

        except ollama.ResponseError as e:
            return jsonify({'error': f'Model error: {str(e)}'}), 500

        except Exception as e:
            return jsonify({'error': f'Failed to generate response: {str(e)}'}), 503

    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500


# ============================================================================
# ORDER MANAGEMENT ENDPOINTS
# ============================================================================

@app.route('/api/orders', methods=['GET'])
def get_orders():
    """
    Get all orders or search with filters

    Query parameters:
    - status: Filter by status
    - client_name: Filter by client name
    - deliverydate: Filter by delivery date
    """
    try:
        db = get_db()

        # Get query parameters for filtering
        filters = {}
        if request.args.get('status'):
            filters['status'] = request.args.get('status')
        if request.args.get('client_name'):
            filters['client_name'] = request.args.get('client_name')
        if request.args.get('deliverydate'):
            filters['deliverydate'] = request.args.get('deliverydate')

        # Search with filters or get all
        if filters:
            orders = db.search_orders(**filters)
        else:
            orders = db.get_all_orders()

        return jsonify({
            'success': True,
            'count': len(orders),
            'orders': orders
        }), 200

    except Exception as e:
        return jsonify({'error': f'Failed to retrieve orders: {str(e)}'}), 500


@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """
    Get a single order by ID
    """
    try:
        db = get_db()
        order = db.get_order(order_id)

        if not order:
            return jsonify({'error': 'Order not found'}), 404

        return jsonify({
            'success': True,
            'order': order
        }), 200

    except Exception as e:
        return jsonify({'error': f'Failed to retrieve order: {str(e)}'}), 500


@app.route('/api/orders', methods=['POST'])
def create_order():
    """
    Create a new order

    Expected JSON payload:
    {
        "deliverydate": "YYYY-MM-DD",
        "status": "string",
        "cost": float,
        "x": float,
        "y": float,
        "z": float,
        "client_name": "string",
        "decedent_first_name": "string",
        "decedent_last_name": "string",
        "production_notes": "string" (optional),
        "general_notes": "string" (optional),
        "client_uploads": ["url1", "url2"] (optional),
        "client_approval": boolean (optional, default: false),
        "taxable": boolean (optional, default: true)
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        # Validate required fields
        required_fields = [
            'deliverydate', 'status', 'cost', 'x', 'y', 'z',
            'client_name', 'decedent_first_name', 'decedent_last_name'
        ]

        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400

        # Validate data types
        try:
            data['cost'] = float(data['cost'])
            data['x'] = float(data['x'])
            data['y'] = float(data['y'])
            data['z'] = float(data['z'])
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid numeric values for cost or dimensions'}), 400

        # Validate client_uploads is a list if provided
        if 'client_uploads' in data and not isinstance(data['client_uploads'], list):
            return jsonify({'error': 'client_uploads must be an array'}), 400

        # Create the order
        db = get_db()
        order_id = db.create_order(data)

        # Retrieve the created order
        order = db.get_order(order_id)

        return jsonify({
            'success': True,
            'message': 'Order created successfully',
            'order': order
        }), 201

    except Exception as e:
        return jsonify({'error': f'Failed to create order: {str(e)}'}), 500


@app.route('/api/orders/<int:order_id>', methods=['PUT'])
def update_order(order_id):
    """
    Update an existing order

    Accepts partial updates - only include fields you want to change
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        # Validate numeric fields if provided
        numeric_fields = ['cost', 'x', 'y', 'z']
        for field in numeric_fields:
            if field in data:
                try:
                    data[field] = float(data[field])
                except (ValueError, TypeError):
                    return jsonify({'error': f'Invalid value for {field}'}), 400

        # Validate client_uploads is a list if provided
        if 'client_uploads' in data and not isinstance(data['client_uploads'], list):
            return jsonify({'error': 'client_uploads must be an array'}), 400

        # Update the order
        db = get_db()
        success = db.update_order(order_id, data)

        if not success:
            return jsonify({'error': 'Order not found'}), 404

        # Retrieve the updated order
        order = db.get_order(order_id)

        return jsonify({
            'success': True,
            'message': 'Order updated successfully',
            'order': order
        }), 200

    except Exception as e:
        return jsonify({'error': f'Failed to update order: {str(e)}'}), 500


@app.route('/api/orders/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    """
    Delete an order by ID
    """
    try:
        db = get_db()
        success = db.delete_order(order_id)

        if not success:
            return jsonify({'error': 'Order not found'}), 404

        return jsonify({
            'success': True,
            'message': f'Order {order_id} deleted successfully'
        }), 200

    except Exception as e:
        return jsonify({'error': f'Failed to delete order: {str(e)}'}), 500


# Run the application
if __name__ == '__main__':
    print("=" * 50)
    print("Email Responder Backend Server")
    print("=" * 50)
    print(f"Model: {MODEL_NAME}")
    print(f"Valid tones: {', '.join(VALID_TONES)}")
    print("Server starting on http://localhost:5001")
    print("=" * 50)

    app.run(debug=True, host='0.0.0.0', port=5001)
