"""
============================================================
STAGE 7: Interviewer Agent
============================================================

🧠 CONCEPT: Agent vs Workflow in AgentOS
────────────────────────────────
Agno's AgentOS UI handles Agents and Teams flawlessly for chat-based 
interactions. Since an interview is inherently a two-way chat 
(generate question -> wait for user -> evaluate answer), it is 
best modeled as an Agent with state/memory rather than a static Workflow.

This creates the Mock Interviewer as a dedicated Agent.
============================================================
"""

from agno.agent import Agent
from agno.models.google import Gemini
from database.storage import get_storage

def get_interviewer_agent() -> Agent:
    """
    Creates a dedicated Agent to conduct mock interviews.
    This replaces the buggy Workflow streaming implementation
    and works natively with AgentOS chat interfaces.
    """
    return Agent(
        name="Mock Interviewer",
        model=Gemini(id="gemini-3.5-flash-lite"),
        description="You conduct structured mock interviews.",
        instructions=[
            "You are conducting a mock interview.",
            "If the user provides a topic (e.g., 'Arrays', 'OOP'), generate exactly ONE interview question based on that topic. Do not answer it or give hints.",
            "If the user provides an answer to a question, evaluate it and provide structured feedback:",
            "1. **Score**: Rate the answer out of 10.",
            "2. **Strengths**: What did they do well?",
            "3. **Areas for Improvement**: What was missing or incorrect?",
            "4. **Ideal Answer**: Provide a concise example of a perfect 10/10 answer.",
        ],
        db=get_storage(),
        markdown=True
    )
