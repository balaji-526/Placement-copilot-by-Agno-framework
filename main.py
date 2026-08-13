import os
import sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from dotenv import load_dotenv
load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    print("=" * 60)
    print("❌ ERROR: GOOGLE_API_KEY not found!")
    print()
    print("Please set up your API key:")
    print(" 1. Copy .env.example to .env")
    print(" 2. Replace 'your_google_api_key_here' with your actual key")
    print(" 3. Get a free key from: https://aistudio.google.com/apikey")
    print("=" * 60)
    sys.exit(1)

from agents.placement_agent import get_placement_agent

def main():
    import uuid
    from agents.team import get_placement_team

    print("=" * 60)
    print("🎓 PLACEMENT COPILOT — Your Placement Preparation Mentor")
    print("=" * 60)
    print()
    print("I can help you with:")
    print(" 📊 DSA & LeetCode problems")
    print(" 💻 Core CS (DBMS, OS, Networks, OOP, Java)")
    print(" 🧮 Aptitude & Logical Reasoning")
    print(" 📝 Resume & Project preparation")
    print(" 🤝 HR Interview preparation")
    print()

    print("Select Mode:")
    print(" 1. Individual Agent (General Placement Mentor)")
    print(" 2. Agent Team (Leader + Domain Specialists)")
    print(" 3. Mock Interview Workflow (Structured Practice)")
    mode_choice = input("Enter 1, 2, or 3: ").strip()

    session_id = str(uuid.uuid4())

    if mode_choice == "3":
        from workflows.interview_workflow import get_interview_workflow
        workflow = get_interview_workflow()
        print("\n🚀 Starting Mock Interview Workflow")
        print("─" * 60)
        topic = input("🧑 Enter interview topic (e.g., 'Binary Trees', 'OS Deadlocks'): ").strip()
        if not topic:
            topic = "General placement interview"
        print("\n🤖 Generating question...")
        
        question_generator = workflow.run(topic=topic)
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
    print("      (The agent remembers your conversation in this session)")
    print()
    print("Type 'quit' or 'exit' to end the session.")
    print("─" * 60)
    print()

    while True:
        try:
            user_input = input("🧑 You: ").strip()
            if user_input.lower() in ("quit", "exit", "q", "bye"):
                print("\n👋 Good luck with your placements! Keep practicing! 🚀")
                break
            if not user_input:
                continue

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
