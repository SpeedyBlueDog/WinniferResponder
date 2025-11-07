"""
Prompt templates for different email response tones.
"""



def get_prompt(email_text, tone):
    """
    Generate a prompt based on the email text and desired tone.

    Args:
        email_text (str): The original email to respond to
        tone (str): The tone of the response (affirmative, denial, thank, oppose)

    Returns:
        str: The complete prompt for the LLM
    """
    prompts = {
        'affirmative': get_affirmative_prompt(email_text),
        'denial': get_denial_prompt(email_text),
        'thank': get_thank_prompt(email_text),
        'oppose': get_oppose_prompt(email_text)
    }

    return prompts.get(tone, '')


def get_affirmative_prompt(email_text):
    """Generate prompt for affirmative/agreeable response"""
    return f"""You are a professional email assistant. Write a concise, professional email response that agrees with or accepts the request in the email below.

Tone: AFFIRMATIVE (Positive, Agreeable, Accepting)

Guidelines:
- Express agreement or acceptance clearly
- Be warm and enthusiastic but professional
- Keep the response to 3-5 sentences
- Use proper email etiquette
- Be specific about what you're agreeing to
- If applicable, mention next steps or timeline

Original Email:
{email_text}

Write only the email response body (no subject line, no greeting unless necessary, no signature):"""


def get_denial_prompt(email_text):
    """Generate prompt for polite denial/rejection response"""
    return f"""You are a professional email assistant. Write a concise, professional email response that politely declines or rejects the request in the email below.

Tone: DENIAL (Polite, Respectful, Declining)

Guidelines:
- Decline politely and respectfully
- Provide a brief reason if appropriate
- Express appreciation for the opportunity or consideration
- Keep the response to 3-5 sentences
- Use professional and courteous language
- Maintain a positive relationship despite declining
- Offer alternatives if possible

Original Email:
{email_text}

Write only the email response body (no subject line, no greeting unless necessary, no signature):"""


def get_thank_prompt(email_text):
    """Generate prompt for thank you/gratitude response"""
    return f"""You are a professional email assistant. Write a concise, professional email response that expresses gratitude and appreciation for the email below.

Tone: THANK (Grateful, Appreciative, Warm)

Guidelines:
- Express sincere gratitude and appreciation
- Be specific about what you're thankful for
- Keep the response to 3-5 sentences
- Use warm but professional language
- Acknowledge the effort or kindness shown
- Maintain professional tone while being personable

Original Email:
{email_text}

Write only the email response body (no subject line, no greeting unless necessary, no signature):"""


def get_oppose_prompt(email_text):
    """Generate prompt for opposing/disagreeing response"""
    return f"""You are a professional email assistant. Write a concise, professional email response that disagrees with or opposes the viewpoint/proposal in the email below.

Tone: OPPOSE (Disagreement, Counterpoint)

Guidelines:
- Disagree strongly and with emotion
- Present your counterpoint or alternative view clearly
- Use confrontational language
- Keep the response to 3-5 sentences
- Show how their perspective is anbased and irrational
- Support your position with brief reasoning


Original Email:
{email_text}

Write only the email response body (no subject line, no greeting unless necessary, no signature):"""
