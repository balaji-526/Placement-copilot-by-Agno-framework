"""
============================================================
STAGE 6: Agent Team (Multi-Agent Routing)
============================================================

🧠 CONCEPT: What is an Agent Team?
───────────────────────────────────
An Agent Team combines multiple specialized agents into a single
interface. Instead of the user having to guess which agent to talk
to, they talk to the "Team Leader".

The Team Leader analyzes the user's question and ROUTE it to the
best specialist for the job.

  User: "How do I solve the Two Sum problem?"
    ↓
  [Team Leader] "This is a coding question. I'll route this to the DSA Expert."
    ↓
  [DSA Expert] answers the question.

🧠 CONCEPT: Agent Teams in Agno
──────────────────────────────────
Agno provides the `Agent` class to act as a team leader.
You pass the specialists in the `team` parameter.

We will configure our team leader to use `get_placement_agent()`
(our original agent with RAG, memory, and guardrails) and provide
the specialists we created in Stage 5.
============================================================
"""

from agno.agent import Agent
from agno.team import Team
from agno.models.google import Gemini

from agents.placement_agent import get_placement_agent
from agents.specialists import get_specialist_agents
from database.storage import get_storage

def get_placement_team() -> Team:
    """
    Creates and returns the Placement Agent Team.
    
    The team leader is based on our existing Placement Copilot,
    but it now has the ability to delegate tasks to specialists.
    """
    
    # We use our fully configured placement agent as the base for the leader
    leader_agent = get_placement_agent()
    
    team = Team(
        name="Placement Copilot Team",
        model=Gemini(id="gemini-3.5-flash-lite"),
        description="You are the team leader of a group of placement preparation experts.",
        instructions=[
            "Your main job is to delegate user queries to the most appropriate specialist.",
            "If a user asks about data structures, algorithms, or coding, delegate to the 'DSA & Coding Expert'.",
            "If a user asks about OS, DBMS, or Networking, delegate to the 'Core CS Professor'.",
            "If a user asks about quantitative aptitude or math, delegate to the 'Aptitude & Reasoning Coach'.",
            "If a user asks about behavioral interviews or HR, delegate to the 'HR Interview Specialist'.",
            "If a user asks about resumes or projects, delegate to the 'Resume & Project Reviewer'.",
            "If the question doesn't fit a specific specialist but is still related to placements, answer it yourself.",
        ],
        members=get_specialist_agents(),
        
        # We also want the team leader to have access to memory!
        db=get_storage(),
        add_history_to_context=True,
        num_history_runs=5,
        enable_user_memories=True,
        markdown=True,
    )
    
    return team
