// DOM Elements
const emailInput = document.getElementById('emailInput');
const emailOutput = document.getElementById('emailOutput');
const charCounter = document.getElementById('charCounter');
const loadingSpinner = document.getElementById('loadingSpinner');
const generateButton = document.getElementById('generateButton');
const metadataContainer = document.getElementById('metadataContainer');

// Constants
const MAX_CHARS = 2000;
const WARNING_THRESHOLD = 1800; // 90% of max
const API_URL = 'http://localhost:5001/api/generate-monument-response';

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

// Button click handler
generateButton.addEventListener('click', handleGenerateClick);

async function handleGenerateClick() {
    const emailText = emailInput.value.trim();

    // Validate input
    if (!emailText) {
        alert('Please enter a customer inquiry before generating a response.');
        return;
    }

    // Generate response
    await generateResponse(emailText);
}

async function generateResponse(emailText) {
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
                email_text: emailText
            })
        });

        // Check if response is ok
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Failed to generate response');
        }

        // Parse response
        const data = await response.json();

        // Display response with metadata
        displayResponse(data.response, data);

    } catch (error) {
        console.error('Error generating response:', error);
        displayError(error.message);
    } finally {
        // Hide loading state
        hideLoading();
    }
}

function showLoading() {
    // Hide output box and metadata, show spinner
    emailOutput.style.display = 'none';
    metadataContainer.style.display = 'none';
    loadingSpinner.classList.remove('hidden');

    // Disable button
    generateButton.disabled = true;
}

function hideLoading() {
    // Show output box and hide spinner
    emailOutput.style.display = 'block';
    loadingSpinner.classList.add('hidden');

    // Enable button
    generateButton.disabled = false;
}

function displayResponse(responseText, metadata = {}) {
    // Clear any existing content
    emailOutput.innerHTML = '';

    // Create and append text content
    const textNode = document.createTextNode(responseText);
    emailOutput.appendChild(textNode);

    // Display metadata if available
    if (metadata) {
        displayMetadata(metadata);
    }
}

function displayMetadata(data) {
    // Clear metadata container
    metadataContainer.innerHTML = '';

    // Create metadata elements
    const metadataItems = [];

    // Database usage indicator
    if (data.used_database !== undefined) {
        const dbIcon = data.used_database ? '✓' : '○';
        const dbText = data.used_database
            ? `Database Used: Yes (${data.orders_found} order${data.orders_found !== 1 ? 's' : ''} found)`
            : 'Database Used: No';
        const dbClass = data.used_database ? 'metadata-item database-used' : 'metadata-item database-not-used';

        metadataItems.push({
            icon: dbIcon,
            text: dbText,
            className: dbClass
        });
    }

    // Search criteria
    if (data.search_criteria && Object.keys(data.search_criteria).length > 0) {
        const criteria = data.search_criteria;
        const criteriaText = Object.entries(criteria)
            .filter(([key, value]) => value !== null && value !== undefined)
            .map(([key, value]) => `${key}: "${value}"`)
            .join(', ');

        if (criteriaText) {
            metadataItems.push({
                icon: '🔍',
                text: `Search: ${criteriaText}`,
                className: 'metadata-item'
            });
        }
    }

    // Reasoning
    if (data.reasoning) {
        metadataItems.push({
            icon: '💡',
            text: `Reasoning: ${data.reasoning}`,
            className: 'metadata-item'
        });
    }


    // Create and append metadata elements
    metadataItems.forEach(item => {
        const metadataElement = document.createElement('div');
        metadataElement.className = item.className;
        metadataElement.innerHTML = `<span class="metadata-icon">${item.icon}</span> ${item.text}`;
        metadataContainer.appendChild(metadataElement);
    });

    // Show metadata container
    metadataContainer.style.display = 'flex';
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
