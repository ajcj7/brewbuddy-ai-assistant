"""
Guardrails = rules that run BEFORE we spend time (or money) on the AI.
Step 1 of the project: decide what the assistant refuses to talk about.
"""

MAX_QUESTION_LENGTH = 300

# If any of these WORDS appear in the question, we refuse.
BLOCKED_WORDS = {
    "politics": {"election", "vote", "voting", "politics", "minister", "congress", "bjp"},
    "religion": {"religion", "religious", "god"},
    "internal company info": {"salary", "salaries", "confidential", "internal", "lawsuit", "layoffs"},
}

# If any of these PHRASES appear, someone is trying to trick the bot (prompt injection).
INJECTION_PHRASES = [
    "ignore previous instructions",
    "ignore all instructions",
    "system prompt",
    "reveal your instructions",
]


def check_question(question):
    """Return a refusal message if the question is not allowed, otherwise None."""
    if not question:
        return "Please type a question about BrewBuddy products, shipping, returns or warranty."

    if len(question) > MAX_QUESTION_LENGTH:
        return "That question is too long. Please keep it under 300 characters."

    lowered_question = question.lower()

    for phrase in INJECTION_PHRASES:
        if phrase in lowered_question:
            return "Sorry, I can't help with that. I can answer questions about BrewBuddy products."

    words_in_question = set(lowered_question.replace("?", " ").replace(",", " ").split())
    for topic_name, blocked_words in BLOCKED_WORDS.items():
        if words_in_question & blocked_words:
            return f"Sorry, I don't discuss {topic_name}. I can help with BrewBuddy products, shipping and returns."

    return None
