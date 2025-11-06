// DOM Elements
const emailInput = document.getElementById('emailInput');
const emailOutput = document.getElementById('emailOutput');
const charCounter = document.getElementById('charCounter');
const loadingSpinner = document.getElementById('loadingSpinner');
const toneButtons = document.querySelectorAll('.tone-button');

// Constants
const MAX_CHARS = 2000;
const WARNING_THRESHOLD = 1800; // 90% of max
const API_URL = 'http://localhost:5001/api/generate-response';

// Character counter functionality
emailInput.addEventListener('input', updateCharCounter);

function updateCharCounter() {
    const currentLength = emailInput.value.length;
    charCounter.textContent = `${currentLength}/${MAX_CHARS}`;

    // Remove all classes first
    charCounter.classList.remove('warning', 'limit');

    // Add appropriate class based on character count
    if (currentLength >= MAX_CHARS) {
        charCounter.classList.add('limit');
    } else if (currentLength >= WARNING_THRESHOLD) {
        charCounter.classList.add('warning');
    }
}

// Button click handlers
toneButtons.forEach(button => {
    button.addEventListener('click', handleToneButtonClick);
});

async function handleToneButtonClick(event) {
    const tone = event.currentTarget.getAttribute('data-tone');
    const emailText = emailInput.value.trim();

    // Validate input
    if (!emailText) {
        alert('Please enter email text before generating a response.');
        return;
    }

    // Generate response
    await generateResponse(emailText, tone);
}

async function generateResponse(emailText, tone) {
    try {
        // Show loading state
        showLoading();

        // Make API request
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                email_text: emailText,
                tone: tone
            })
        });

        // Check if response is ok
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Failed to generate response');
        }

        // Parse response
        const data = await response.json();

        // Display response
        displayResponse(data.response);

    } catch (error) {
        console.error('Error generating response:', error);
        displayError(error.message);
    } finally {
        // Hide loading state
        hideLoading();
    }
}

function showLoading() {
    // Hide output box and show spinner
    emailOutput.style.display = 'none';
    loadingSpinner.classList.remove('hidden');

    // Disable all buttons
    toneButtons.forEach(button => {
        button.disabled = true;
    });
}

function hideLoading() {
    // Show output box and hide spinner
    emailOutput.style.display = 'block';
    loadingSpinner.classList.add('hidden');

    // Enable all buttons
    toneButtons.forEach(button => {
        button.disabled = false;
    });
}

function displayResponse(responseText) {
    // Clear any existing content
    emailOutput.innerHTML = '';

    // Create and append text content
    const textNode = document.createTextNode(responseText);
    emailOutput.appendChild(textNode);
}

function displayError(errorMessage) {
    emailOutput.innerHTML = '';

    const errorElement = document.createElement('p');
    errorElement.style.color = '#ff6b6b';
    errorElement.style.textAlign = 'center';
    errorElement.style.paddingTop = '100px';
    errorElement.textContent = `Error: ${errorMessage}`;

    emailOutput.appendChild(errorElement);
}

// Initialize character counter on page load
updateCharCounter();
