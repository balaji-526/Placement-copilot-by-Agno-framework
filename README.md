# 🎓 Placement Copilot

A comprehensive, beginner-friendly **Student Placement Helper Agent** built using **Python, Agno (formerly Phidata), and Gemini 2.5 Pro**.

The Placement Copilot acts as your personal technical mentor, focusing exclusively on software engineering placements, DSA, core CS topics, and interview preparation.

## 🚀 Features

* **Strict Domain Focus (Guardrails):** The agent only answers placement and interview-related questions. Attempting to chat about unrelated topics or inject prompts is blocked.
* **Agentic RAG (Retrieval-Augmented Generation):** Upload your own PDFs (like university notes or a resume) and the agent can answer questions based on those documents.
* **Smart Memory:**
  * Remembers the current conversation context (Conversation History).
  * Learns facts about you across sessions (e.g., "User struggles with Dynamic Programming").
* **Multi-Agent Team:** A group of specialized experts (DSA, Core CS, Aptitude, HR, Resume) orchestrated by a Team Leader to answer your queries dynamically.
* **Mock Interview Workflow:** A structured workflow to help you practice technical or behavioral questions.
* **Streamlit UI:** A beautiful local web application to interact with your Copilot, upload PDFs, and switch modes seamlessly.

## 🛠️ Project Architecture (8 Stages)

1. **Basic Agent + Gemini:** `placement_agent.py` configured with Gemini 2.5 Pro.
2. **Knowledge + RAG:** `pdf_knowledge.py` using ChromaDB and `text-embedding-004`.
3. **Memory + SQLite:** `storage.py` for persistent user sessions and memories.
4. **Guardrails:** `placement_guardrails.py` to prevent prompt injection and filter non-placement queries.
5. **Specialist Agents:** `specialists.py` containing customized agents for DSA, HR, etc.
6. **Agent Team:** `team.py` that delegates tasks to the right specialist.
7. **Mock Interview Workflow:** `interview_workflow.py` for structured interview simulation.
8. **AgentOS Backend:** `agent_os.py` exposing a powerful native Agno FastAPI server for the UI.

## ⚙️ Installation & Setup

1. **Clone or Download the Repository**
2. **Create a Virtual Environment**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate   # On Windows
   # source venv/bin/activate  # On Mac/Linux
   ```
3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install fastapi uvicorn
   ```
4. **Configure API Keys**
   * Copy `.env.example` to `.env`
   * Replace `your_google_api_key_here` with your actual Google Gemini API Key.

## 🏃‍♂️ Running the Copilot

### Option 1: AgentOS UI (Recommended)
This runs a local FastAPI backend using Agno's native AgentOS architecture.
```bash
python agent_os.py
```
Once the server is running on port 7777, you can interact with your agents visually by navigating to [app.agno.com](https://app.agno.com) and connecting it to your `localhost:7777` endpoint.

### Option 2: Command Line Interface (CLI)
Provides a lightweight terminal interface to chat locally.
```bash
python main.py
```

## 📚 Uploading Knowledge (PDFs)

1. **Via UI (Recommended):** Use the sidebar in the Streamlit app to upload PDFs directly. It automatically loads and embeds them.
2. **Via Script:** Drop your PDFs into `knowledge/documents/` and run:
   ```bash
   python scripts/load_knowledge.py
   ```

## 💡 Example Queries

* **DSA:** "Explain the Two Sum problem approach."
* **Core CS:** "What is an OS deadlock?"
* **RAG:** "Based on my uploaded DBMS_Notes.pdf, what are the normal forms?"
* **HR:** "How do I answer 'What is your biggest weakness'?"
* **Mock Interview:** Use the Mock Interview Workflow and type "Binary Trees".

---
*Built with [Agno](https://github.com/agno-ai/agno).*
