import random

MOCK_SUGGESTIONS = [
    "Clarify the project requirements before starting.",
    "Break the task into smaller, manageable steps.",
    "Focus on delivering a minimal viable solution first.",
    "Review similar past projects for inspiration.",
    "Communicate progress regularly with stakeholders."
]

def generate_suggestion(description: str) -> str:
    return random.choice(MOCK_SUGGESTIONS)