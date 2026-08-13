

import os
import sys
from dotenv import load_dotenv

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

load_dotenv()

from agno.os.app import AgentOS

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

    placement_agent = get_placement_agent()
    placement_team = get_placement_team()
    interviewer_agent = get_interviewer_agent()
    

    knowledge_base = get_knowledge_base()
    

    os_app = AgentOS(
        name="Placement Copilot OS",
        description="Your ultimate AI mentor for software engineering placements and interviews.",
        agents=[placement_agent, interviewer_agent],
        teams=[placement_team],
        workflows=[],
        knowledge=[knowledge_base],
        db=get_storage(),
        telemetry=False,
        tracing=False
    )
    
    return os_app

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
    
    os_app.serve(app="agent_os:app", host="127.0.0.1", port=7777, reload=True)
