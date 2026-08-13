"""
============================================================
STAGE 1: CLI Entry Point
============================================================

🧠 CONCEPT: How does agent.print_response() work?
───────────────────────────────────────────────────
When you call `agent.print_response("your question")`, here's
what happens internally:

  1. Agno takes your message ("your question")
  2. Constructs a FULL PROMPT by combining:
     - System prompt (from `description` + `instructions`)
     - Conversation history (if memory is enabled — Stage 3)
     - Retrieved knowledge (if RAG is enabled — Stage 2)
     - Your new message
  3. Sends this full prompt to Gemini via the Google GenAI SDK
  4. Receives the streaming response
  5. Prints it to the terminal with Markdown formatting

The key insight: YOUR single line of code triggers a complex
pipeline that Agno manages for you.

🧠 CONCEPT: Why load .env file?
─────────────────────────────────
The `dotenv` library reads your `.env` file and sets the values
as environment variables. This is how we provide the GOOGLE_API_KEY
to the Gemini model without hardcoding it in source code.

NEVER commit your actual `.env` file to Git!
============================================================
"""

import os
import sys

# ── Fix Windows terminal encoding ──
# Windows PowerShell uses cp1252 by default, which can't handle
# emoji and special characters. Force UTF-8 output.
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# ── Load environment variables from .env file ──
# This MUST happen before importing the agent, because the
# Gemini model reads GOOGLE_API_KEY during initialization.
from dotenv import load_dotenv
load_dotenv()

# ── Validate API key is set ──
if not os.getenv("GOOGLE_API_KEY"):
    print("=" * 60)
    print("❌ ERROR: GOOGLE_API_KEY not found!")
    print()
    print("Please set up your API key:")
    print("  1. Copy .env.example to .env")
    print("  2. Replace 'your_google_api_key_here' with your actual key")
    print("  3. Get a free key from: https://aistudio.google.com/apikey")
    print("=" * 60)
    sys.exit(1)

# ── Import our placement agent ──
# Now that the environment is configured, we can safely import
# the agent (which initializes the Gemini model).
from agents.placement_agent import get_placement_agent


def main():
    """
    CLI chat loop for the Placement Copilot.

    Stage 3 additions:
    - Session ID management: Each conversation gets a unique ID
      so the agent can track history and build memories.
    - The agent now remembers what you said earlier in the session
      and learns facts about you across sessions.
    
    Stage 6 additions:
    - Added team mode selection.
    """
    import uuid
    from agents.team import get_placement_team

    # ── Welcome Message ──
    print("=" * 60)
    print("🎓 PLACEMENT COPILOT — Your Placement Preparation Mentor")
    print("=" * 60)
    print()
    print("I can help you with:")
    print("  📊 DSA & LeetCode problems")
    print("  💻 Core CS (DBMS, OS, Networks, OOP, Java)")
    print("  🧮 Aptitude & Logical Reasoning")
    print("  📝 Resume & Project preparation")
    print("  🤝 HR Interview preparation")
    print()

    # ── Mode Selection (Stage 6 & 7) ──
    print("Select Mode:")
    print("  1. Individual Agent (General Placement Mentor)")
    print("  2. Agent Team (Leader + Domain Specialists)")
    print("  3. Mock Interview Workflow (Structured Practice)")
    
    mode_choice = input("Enter 1, 2, or 3: ").strip()
    
    # ── Generate a unique session ID ──
    session_id = str(uuid.uuid4())

    if mode_choice == "3":
        # Run Mock Interview Workflow (Stage 7)
        from workflows.interview_workflow import get_interview_workflow
        workflow = get_interview_workflow()
        
        print("\n🚀 Starting Mock Interview Workflow")
        print("─" * 60)
        
        topic = input("🧑 Enter interview topic (e.g., 'Binary Trees', 'OS Deadlocks'): ").strip()
        if not topic:
            topic = "General placement interview"
            
        print("\n🤖 Generating question...")
        # Get the question
        question_generator = workflow.run(topic=topic)
        # Assuming workflow returns an iterator of RunResponse, we need to print it
        for chunk in question_generator:
            if hasattr(chunk, 'content') and chunk.content:
                print(chunk.content, end="")
        print("\n")
        
        user_answer = input("🧑 Your Answer: ").strip()
        
        print("\n🤖 Evaluating your answer...")
        evaluation_generator = workflow.run(topic=topic, user_answer=user_answer)
        for chunk in evaluation_generator:
            if hasattr(chunk, 'content') and chunk.content:
                print(chunk.content, end="")
        print("\n")
        
        print("👋 Mock interview finished. Run the script again to do another one! 🚀")
        return

    elif mode_choice == "2":
        from agents.team import get_placement_team
        agent = get_placement_team()
        mode_name = "Agent Team Mode"
    else:
        agent = get_placement_agent()
        mode_name = "Individual Agent Mode"

    print(f"\n🚀 Starting in {mode_name}")
    print(f"📌 Session ID: {session_id[:8]}...")
    print("   (The agent remembers your conversation in this session)")
    print()
    print("Type 'quit' or 'exit' to end the session.")
    print("─" * 60)
    print()

    # ── Chat Loop ──
    while True:
        try:
            # Get user input
            user_input = input("🧑 You: ").strip()

            # Check for exit commands
            if user_input.lower() in ("quit", "exit", "q", "bye"):
                print("\n👋 Good luck with your placements! Keep practicing! 🚀")
                break

            # Skip empty input
            if not user_input:
                continue

            # ── Send to Agent ──
            print()
            agent.print_response(
                user_input,
                session_id=session_id,
                stream=True,
            )
            print()

        except KeyboardInterrupt:
            print("\n\n👋 Session ended. Good luck with your placements! 🚀")
            break


if __name__ == "__main__":
    main()

