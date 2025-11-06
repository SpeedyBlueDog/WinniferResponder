from flask import Flask, request, jsonify
from flask_cors import CORS
import ollama
from prompts import get_prompt

# Initialize Flask app
app = Flask(__name__)

# Enable CORS for frontend communication
CORS(app, origins=['http://localhost:8000', 'http://127.0.0.1:8000'])

# Constants
MAX_CHARS = 2000
VALID_TONES = ['affirmative', 'denial', 'thank', 'oppose']
MODEL_NAME = 'llama3.2:3b'

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Email Responder API is running'}), 200

# Main API endpoint for generating responses
@app.route('/api/generate-response', methods=['POST'])
def generate_response():
    """
    Generate an email response based on input text and tone.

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
