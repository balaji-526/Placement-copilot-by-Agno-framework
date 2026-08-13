"""
============================================================
STAGE 8: AgentOS
============================================================

This file launches the Placement Copilot as an AgentOS.
AgentOS provides a powerful FastAPI backend for your agents.

You can connect to this local server using the official Agno UI:
👉 https://app.agno.com
============================================================
"""

import os
import sys
from dotenv import load_dotenv

# ── Ensure project root is in path ──
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

load_dotenv()

# Import the AgentOS class
from agno.os.app import AgentOS

# Import our agents and workflows
from agents.placement_agent import get_placement_agent
from agents.team import get_placement_team
from workflows.interview_workflow import get_interviewer_agent
from knowledge.pdf_knowledge import get_knowledge_base
from database.storage import get_storage

import sys
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

def get_agent_os() -> AgentOS:
    """
    Creates and configures the AgentOS application.
    """
    # 1. Initialize the agents and workflows
    placement_agent = get_placement_agent()
    placement_team = get_placement_team()
    interviewer_agent = get_interviewer_agent()
    
    # 2. Get the knowledge base
    knowledge_base = get_knowledge_base()
    
    # 3. Create the AgentOS instance
    os_app = AgentOS(
        name="Placement Copilot OS",
        description="Your ultimate AI mentor for software engineering placements and interviews.",
        agents=[placement_agent, interviewer_agent],
        teams=[placement_team],
        workflows=[],
        knowledge=[knowledge_base],
        db=get_storage(),
        # Telemetry and tracing can be enabled here if desired
        telemetry=False,
        tracing=False
    )
    
    return os_app

# The global app instance used for serving
os_app = get_agent_os()
app = os_app.get_app()

if __name__ == "__main__":
    print("===============================================================")
    print("🚀 Starting Placement Copilot AgentOS")
    print("===============================================================")
    print("The backend is running locally on port 7777.")
    print("To interact with the UI, open your browser to:")
    print("👉 https://app.agno.com")
    print("And connect it to localhost:7777")
    print("===============================================================\n")
    
    # Serve the AgentOS app using uvicorn implicitly via the .serve() method
    os_app.serve(app="agent_os:app", host="127.0.0.1", port=7777, reload=True)
