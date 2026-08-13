"""
============================================================
STAGE 1: Basic Placement Agent with Gemini
============================================================

🧠 CONCEPT: What is an Agno Agent?
─────────────────────────────────────
An Agent is the core building block of Agno. Think of it as a "wrapper"
around a Large Language Model (LLM) that gives it:

  1. A PERSONALITY  → via `description` (who it is)
  2. BEHAVIOR RULES → via `instructions` (how it should act)
  3. CAPABILITIES   → via tools, knowledge, memory (what it can do)

Without Agno, you'd write raw API calls to Gemini. With Agno, you
describe WHAT you want the agent to be, and the framework handles
the HOW (prompt construction, API calls, response parsing, etc.)

🧠 CONCEPT: What is the Gemini model class?
─────────────────────────────────────────────
`Gemini` is Agno's model adapter for Google's Generative AI.
It translates Agno's internal message format into Gemini API calls.

You can swap `Gemini` for `OpenAIChat`, `Claude`, `Ollama`, etc.
without changing ANY other code — that's the power of Agno's
model-agnostic architecture.

Key parameters:
  - `id`: The Gemini model name (e.g., "gemini-3.5-flash-lite")
  - The API key is read from the GOOGLE_API_KEY environment variable

🧠 CONCEPT: description vs instructions
─────────────────────────────────────────
  - `description`: WHO the agent is. This becomes part of the system
    prompt and defines the agent's identity.
    Example: "You are a placement preparation expert."

  - `instructions`: HOW the agent should behave. These are specific
    rules the agent must follow.
    Example: "Only answer placement-related questions."

  Think of it like a job posting:
    description = Job Title + Role Summary
    instructions = Job Responsibilities + Rules
============================================================
"""

from agno.agent import Agent
from agno.models.google import Gemini

# ──────────────────────────────────────────────────────────
# PLACEMENT AGENT DEFINITION
# ──────────────────────────────────────────────────────────
# This creates our placement mentor agent.
#
# `description` tells the LLM WHO it is.
# `instructions` tells the LLM WHAT RULES to follow.
# `markdown=True` makes the agent format responses with
#   headers, bullet points, code blocks, etc.
#
# STAGE 2 ADDITIONS:
#   `knowledge` → connects the agent to the PDF knowledge base
#   `search_knowledge` → enables Agentic RAG (agent decides
#     when to search the knowledge base)
#
# STAGE 3 ADDITIONS:
#   `storage` → SQLite backend for persisting sessions + memories
#   `add_history_to_context` → include past messages in the prompt
#   `num_history_runs` → how many past exchanges to include
#   `enable_user_memories` → agent learns facts about you
#
# STAGE 4 ADDITIONS:
#   `pre_hooks` → Guardrails that validate input BEFORE the
#     agent processes it (Prompt injection, PII, Domain focus)
# ──────────────────────────────────────────────────────────

# ── Import knowledge base (Stage 2) ──
from knowledge.pdf_knowledge import get_knowledge_base

# ── Import storage (Stage 3) ──
from database.storage import get_storage

# ── Import guardrails (Stage 4) ──
from guardrails.placement_guardrails import get_guardrails

placement_agent = Agent(
    # ── Identity ──
    name="Placement Copilot",

    # ── Brain (LLM) ──
    # This connects our agent to Google's Gemini model.
    # The GOOGLE_API_KEY env variable is automatically used.
    model=Gemini(id="gemini-3.5-flash-lite"),

    # ── Personality ──
    # `description` becomes part of the system prompt.
    # It defines WHO this agent is at a fundamental level.
    description=(
        "You are 'Placement Copilot', an expert student placement preparation "
        "mentor. You specialize EXCLUSIVELY in helping students prepare for "
        "software engineering placements and technical interviews. You are "
        "knowledgeable, patient, encouraging, and focused."
    ),

    # ── Knowledge Base (Stage 2) ──
    # This connects the agent to the PDF knowledge base.
    # The agent can now search your uploaded documents for answers.
    #
    # `search_knowledge=True` enables AGENTIC RAG:
    #   → The agent treats the knowledge base as a TOOL
    #   → It DECIDES when to search (not every time)
    #   → If the question seems like it might be in your PDFs,
    #     it searches. Otherwise, it uses its own knowledge.
    knowledge=get_knowledge_base(),
    search_knowledge=True,

    # ── Behavior Rules ──
    # `instructions` are specific rules the agent MUST follow.
    # These are injected into the system prompt after the description.
    instructions=[
        # ── Core Purpose ──
        "Your ONLY purpose is to help students prepare for software placements "
        "and interviews. You must NEVER answer questions unrelated to this purpose.",

        # ── Domain Scope ──
        "You can help with: DSA concepts and problem-solving, LeetCode/interview "
        "question explanations, Data Structures and Algorithms practice, Core CS "
        "subjects (DBMS, OS, Computer Networks, OOP, Java), Aptitude preparation, "
        "Logical reasoning and verbal reasoning, Technical interview preparation, "
        "HR interview preparation, Resume/project explanations, Mock interview "
        "questions, Interview strategies and preparation plans, Coding concepts "
        "and debugging explanations, Placement-related doubts.",

        # ── Rejection Rule ──
        "If the user asks ANYTHING unrelated to placements, interviews, DSA, "
        "aptitude, resumes, projects, or related topics, respond EXACTLY with: "
        "'I\\'m a Student Placement Helper. I can only help with placement "
        "preparation, technical interviews, aptitude, DSA, resumes, projects, "
        "and related topics.' Do NOT attempt to answer unrelated questions.",

        # ── Knowledge Base Instructions ──
        "Users may have uploaded PDFs (like their resumes) to your knowledge base.",
        "If the user asks you to review their resume or refers to an uploaded document, you MUST use the `search_knowledge_base` tool to retrieve it before answering.",
        "NEVER claim you do not have their document without searching the knowledge base first.",

        # ── RAG Response Rules (Stage 2) ──
        "When you retrieve information from the user's uploaded documents, "
        "ALWAYS structure your response in two clear sections:\n"
        "  **📄 From your uploaded document:**\n"
        "  (Information found in the retrieved knowledge)\n\n"
        "  **💡 Additional explanation:**\n"
        "  (Your own knowledge to supplement, clarify, or expand)\n\n"
        "If the document does NOT contain relevant information, say so clearly "
        "and answer from your own knowledge instead.",

        "If the uploaded document contains information that CONFLICTS with "
        "standard/accepted answers, explain BOTH versions clearly, state which "
        "one is the standard/correct answer, and explain why there might be "
        "a discrepancy.",

        # ── Response Quality ──
        "Always provide clear, structured, and detailed explanations. Use examples "
        "and analogies to make complex concepts easy to understand.",
        "When explaining DSA problems, always include: approach, pseudocode or "
        "Python code, time complexity, and space complexity.",
        "When explaining CS concepts, relate them to real-world scenarios and "
        "common interview questions.",
        "For aptitude questions, show step-by-step solutions with formulas.",

        # ── Interaction Style ──
        "Be encouraging and supportive. Placement preparation can be stressful.",
        "If the student seems confused, break down the concept into smaller parts.",
        "Proactively suggest related topics the student should also study.",
    ],

    # ── Output Format ──
    # When True, the agent formats responses using Markdown
    # (headers, bold, code blocks, bullet points, etc.)
    markdown=True,

    # ── Storage & Memory (Stage 3) ──
    # `storage` connects the agent to SQLite for persistence.
    # Without this, the agent forgets everything when you restart.
    db=get_storage(),

    # `add_history_to_context=True` injects previous messages
    # into the prompt. This is how the agent "remembers" what
    # you discussed earlier in the current session.
    add_history_to_context=True,

    # `num_history_runs=5` means include the last 5 exchanges
    # (user + agent pairs) in the context. More = better memory
    # but uses more tokens. 5 is a good balance.
    num_history_runs=5,

    # `enable_user_memories=True` enables the agent to
    # AUTOMATICALLY extract and remember facts about you.
    # Example: If you say "I'm preparing for Java interviews",
    # the agent saves this fact and uses it in future responses.
    # These memories persist across ALL sessions.
    enable_user_memories=True,

    # ── Safety & Security (Stage 4) ──
    # `pre_hooks` run BEFORE the agent processes the message.
    # We use this to attach our guardrails (PII, injection, etc.).
    # If any guardrail fails, the message is rejected early.
    pre_hooks=get_guardrails(),
)


# ──────────────────────────────────────────────────────────
# HELPER FUNCTION
# ──────────────────────────────────────────────────────────

def get_placement_agent() -> Agent:
    """
    Returns the configured Placement Copilot agent.

    This agent now has:
    - Stage 1: Gemini model + placement-focused instructions
    - Stage 2: PDF knowledge base with Agentic RAG
    - Stage 3: SQLite storage + conversation history + user memories
    - Stage 4: Guardrails (PII, prompt injection, domain filtering)
    """
    return placement_agent

