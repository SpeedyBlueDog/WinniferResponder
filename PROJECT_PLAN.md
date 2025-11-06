# Email Responder - Project Plan

## Project Overview
A local web application that analyzes email text and generates responses using a locally-hosted LLM (Llama 3.2-3B). The user pastes email content, selects a response tone, and receives an AI-generated reply.

## Technical Specifications

### Hardware & Environment
- **Machine**: Apple M4 Max with 36GB memory
- **Deployment**: 100% local - no external APIs or cloud services
- **Model Storage**: All model weights stored locally on this machine

### Tech Stack
- **Frontend**: Pure HTML/CSS/JavaScript (no frameworks)
- **Backend**: Python with Flask
- **Model**: Llama 3.2-3B via Ollama
- **Model Hosting**: Local inference only (Ollama manages model files at `~/.ollama/models/`)

### Design Specifications
**Color Palette:**
- Dark Green: `#06362D`
- Cal Poly Green: `#155332`
- Vanilla: `#DEE2B1`
- Gold: `#FFD500`
- Goldenrod: `#D1A505`

**Typography:**
- Font: Bodoni Moda

**Layout:**
- Top Left: Text input box (for incoming email)
- Top Right: Text output box (for generated response)
- Bottom: 4 buttons for tone selection (Affirmative, Denial, Thank, Oppose)
- Character Limit: 2000 characters for input
- Loading indicator during model processing

### Feature Set (Version 1)
**Included:**
- Email text input with character counter
- 4 predefined response tones
- Loading spinner during generation
- Generated response display

**Excluded (Future Versions):**
- Custom instructions field
- Edit/regenerate functionality
- Copy-to-clipboard
- Custom training
- Remote deployment

---

## Detailed Task List

### Phase 1: Frontend Development

#### Task 1: Set up project structure
**Create folder structure:**
```
EmailResponder/
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── script.js
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── prompts.py
├── docs/
└── PROJECT_PLAN.md (this file)
```

**Deliverable**: Clean project organization for separation of concerns

---

#### Task 2: Create HTML frontend
**File**: `frontend/index.html`

**Requirements:**
- Text input box (top left) - `<textarea>` with id for email input
- Text output box (top right) - `<textarea>` or `<div>` for displaying generated response (read-only)
- 4 buttons below: "Affirmative", "Denial", "Thank", "Oppose"
- Character counter display (e.g., "1450/2000")
- Hidden loading spinner element (shown during API calls)

**Structure:**
- Use semantic HTML5 elements
- Include proper meta tags for charset and viewport
- Link to `styles.css` and `script.js`
- Add data attributes to buttons for tone identification (e.g., `data-tone="affirmative"`)

---

#### Task 3: Add CSS styling
**File**: `frontend/styles.css`

**Requirements:**
- Import Bodoni Moda font (Google Fonts)
- Apply color palette to UI elements:
  - Background: Dark Green (#06362D) or Cal Poly Green (#155332)
  - Text: Vanilla (#DEE2B1)
  - Buttons: Gold (#FFD500) with Goldenrod (#D1A505) hover state
- Layout: CSS Grid or Flexbox for responsive positioning
- Style textareas with borders, padding, readable font size
- Button styling: clear hover states, cursor pointer
- Loading spinner styling (CSS animation)

**Design Goals:**
- Clean, professional appearance
- Good contrast for readability
- Clear visual feedback for interactions

---

#### Task 4: Add loading spinner/indicator
**Implementation:**
- Create a spinner element in HTML (hidden by default)
- Style with CSS animations (rotating circle or pulsing dots)
- Show spinner when user clicks tone button
- Hide spinner when API response returns
- Disable buttons during loading to prevent double-submission

---

#### Task 5: Add character count and limit
**File**: `frontend/script.js`

**Requirements:**
- JavaScript event listener on input textarea (`input` event)
- Update character counter display in real-time
- Enforce 2000 character maximum (prevent further input or truncate)
- Visual feedback when approaching/reaching limit (color change)
- Example display: "0/2000" → "1450/2000" → "2000/2000" (red text)

---

### Phase 2: Backend & Model Setup

#### Task 6: Set up Python Flask backend
**File**: `backend/app.py`

**Requirements:**
- Create basic Flask application structure
- Set up CORS to allow frontend requests (from `localhost`)
- Configure Flask to serve frontend files OR run frontend separately
- Add basic health check endpoint (`/health` or `/`)
- Set Flask to development mode for local testing

**Dependencies** (`backend/requirements.txt`):
```
Flask==3.0.0
flask-cors==4.0.0
ollama==0.1.0  # Python client for Ollama
```

**Run command**: `python app.py` (defaults to `http://localhost:5000`)

---

#### Task 7: Install Ollama and download Llama 3.2-3B
**Steps:**
1. Install Ollama for macOS:
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   # OR download from https://ollama.com
   ```

2. Download Llama 3.2-3B model:
   ```bash
   ollama pull llama3.2:3b
   ```

3. Test model locally:
   ```bash
   ollama run llama3.2:3b "Hello, test message"
   ```

**Verification:**
- Model files stored at `~/.ollama/models/`
- Model runs successfully from terminal
- No internet connection required after download

---

#### Task 8: Create Flask API endpoint
**File**: `backend/app.py`

**Endpoint**: `POST /api/generate-response`

**Request Body** (JSON):
```json
{
  "email_text": "string (max 2000 chars)",
  "tone": "affirmative|denial|thank|oppose"
}
```

**Response** (JSON):
```json
{
  "response": "Generated email response text",
  "tone": "affirmative"
}
```

**Error Response**:
```json
{
  "error": "Error message description"
}
```

**Validation:**
- Check `email_text` exists and is not empty
- Check `email_text` length ≤ 2000 characters
- Check `tone` is one of 4 valid options
- Return 400 status code for validation errors

---

#### Task 9: Integrate Llama 3.2-3B with Flask backend
**File**: `backend/app.py`

**Implementation:**
- Import Ollama Python client
- Create function to call Ollama API with prompt
- Use model name: `llama3.2:3b`
- Set reasonable parameters:
  - Temperature: 0.7 (balance creativity/consistency)
  - Max tokens: 300-500 (sufficient for email responses)
- Handle timeouts (set timeout to 30-60 seconds)
- Catch and handle model errors gracefully

**Example code structure:**
```python
import ollama

def generate_response(email_text, tone):
    prompt = create_prompt(email_text, tone)
    response = ollama.generate(
        model='llama3.2:3b',
        prompt=prompt,
        options={'temperature': 0.7}
    )
    return response['response']
```

---

#### Task 10: Create prompt templates for each tone
**File**: `backend/prompts.py`

**Requirements:**
- Create 4 distinct prompt templates for each tone:
  1. **Affirmative**: Agree/accept the request positively
  2. **Denial**: Politely decline or reject the request
  3. **Thank**: Express gratitude and acknowledgment
  4. **Oppose**: Respectfully disagree or present counterpoint

**Prompt Structure:**
```
You are an email assistant. Write a professional email response to the following email.

Tone: [AFFIRMATIVE/DENIAL/THANK/OPPOSE]
Guidelines: [Specific instructions for this tone]

Original Email:
{email_text}

Response:
```

**Prompt Engineering Tips:**
- Be specific about tone and style
- Include examples if model struggles
- Instruct model to be concise (3-5 sentences)
- Request professional, grammatically correct language
- Avoid overly formal or robotic language

---

### Phase 3: Integration & Testing

#### Task 11: Connect frontend JavaScript to Flask API
**File**: `frontend/script.js`

**Requirements:**
- Add event listeners to all 4 tone buttons
- On button click:
  1. Get email text from input textarea
  2. Validate text is not empty
  3. Show loading spinner
  4. Make POST request to `/api/generate-response` with `fetch()`
  5. Parse JSON response
  6. Display generated response in output box
  7. Hide loading spinner

**Fetch Example:**
```javascript
fetch('http://localhost:5000/api/generate-response', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    email_text: inputText,
    tone: 'affirmative'
  })
})
.then(response => response.json())
.then(data => {
  // Display data.response
})
```

---

#### Task 12: Add error handling
**Files**: `frontend/script.js`, `backend/app.py`

**Frontend Error Handling:**
- Catch fetch errors (network failures)
- Handle non-200 status codes
- Display user-friendly error messages
- Hide loading spinner on errors
- Re-enable buttons after errors

**Backend Error Handling:**
- Try-catch blocks around model calls
- Handle Ollama connection failures
- Validate all inputs
- Return appropriate HTTP status codes:
  - 400: Bad request (validation errors)
  - 500: Server error (model failures)
  - 503: Service unavailable (Ollama not running)

**Error Messages:**
- "Please enter email text before generating a response"
- "Character limit exceeded (max 2000)"
- "Failed to generate response. Please try again."
- "Model service unavailable. Ensure Ollama is running."

---

#### Task 13: Test all 4 tone options
**Testing Checklist:**

Create test emails for each scenario:
1. **Affirmative Test**: Meeting request, collaboration invitation
2. **Denial Test**: Request you need to decline, unavailable dates
3. **Thank Test**: Someone helped you, received a gift, appreciation
4. **Oppose Test**: Disagreement with proposal, alternative suggestion

**Validation:**
- Verify each tone produces appropriate response
- Check response quality and coherence
- Test with various email lengths (short, medium, long)
- Test edge cases:
  - Empty input
  - Very short input (1 word)
  - Maximum length input (2000 chars)
  - Special characters in email

**Performance Testing:**
- Measure response time (should be 3-10 seconds on M4 Max)
- Verify model runs without errors
- Check memory usage stays reasonable

---

#### Task 14: Bug fixes and performance tweaks
**Areas to Review:**

1. **UI/UX Issues:**
   - Button states (disabled during loading)
   - Text overflow handling
   - Responsive design on different screen sizes
   - Clear output box before new generation

2. **Performance:**
   - Optimize model parameters if responses too slow
   - Consider caching if needed (future)
   - Minimize JavaScript execution

3. **Model Quality:**
   - Adjust prompts if responses are off-tone
   - Tune temperature if responses too random/repetitive
   - Add prompt constraints if responses too long/short

4. **Code Quality:**
   - Add comments to complex functions
   - Remove console.log statements
   - Organize code into logical sections
   - Follow PEP 8 (Python) and standard JS conventions

---

## Running the Application

### Start Backend:
```bash
cd backend
pip install -r requirements.txt
python app.py
# Backend runs on http://localhost:5000
```

### Start Frontend:
Option 1: Open `frontend/index.html` in browser (if Flask serves it)
Option 2: Use simple HTTP server:
```bash
cd frontend
python -m http.server 8000
# Frontend runs on http://localhost:8000
```

### Verify Ollama is Running:
```bash
ollama list  # Should show llama3.2:3b
ollama serve  # Start Ollama service if not running
```

---

## Important Constraints & Decisions

1. **Local-Only**: No external API calls or internet required (after initial model download)
2. **No Custom Instructions**: Version 1 keeps it simple - only predefined tones
3. **Character Limit**: 2000 chars balances usability and model context window
4. **Model Choice**: Llama 3.2-3B chosen for speed on M4 Max hardware
5. **Simple Tech Stack**: Pure HTML/CSS/JS + Flask keeps dependencies minimal

---

## Future Enhancements (Post-V1)

- Custom instructions field
- Copy-to-clipboard button
- Edit and regenerate functionality
- Response history/save functionality
- Custom fine-tuned model with uploaded weights
- More tone options
- Email formatting preservation
- Multi-language support

---

## Troubleshooting

**Model won't run:**
- Ensure Ollama is installed: `ollama --version`
- Check model is downloaded: `ollama list`
- Start Ollama service: `ollama serve`

**CORS errors:**
- Verify Flask-CORS is installed and configured
- Check frontend URL matches CORS allowed origins

**Slow responses:**
- Normal: 3-10 seconds on M4 Max
- Check Activity Monitor for memory/CPU usage
- Consider using smaller model (Llama 3.2-1B) if needed

**Empty responses:**
- Check prompt templates in `prompts.py`
- Verify model is receiving input correctly (add logging)
- Test model directly with `ollama run llama3.2:3b`
