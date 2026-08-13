"""
============================================================
STAGE 3: SQLite Storage for Memory & Sessions
============================================================

🧠 CONCEPT: Three Types of "Memory" in AI Agents
──────────────────────────────────────────────────────────────
Understanding the difference between these three is CRUCIAL:

1. CONVERSATION HISTORY (Session Storage)
   ─────────────────────────────────────────
   WHAT: The raw chat messages (user said X, agent said Y)
   WHERE: Stored in SQLite, grouped by session_id
   WHEN USED: Injected into the prompt so the agent remembers
     what was said earlier in THIS conversation
   ANALOGY: Like scrolling up in WhatsApp to see old messages

   In Agno:
     `add_history_to_context=True` → enables this
     `num_history_runs=5` → how many past exchanges to include

2. AGENT MEMORY (User Memories)
   ─────────────────────────────────────────
   WHAT: Distilled FACTS about the user that the agent learns
   WHERE: Stored in SQLite, persists across ALL sessions
   WHEN USED: The agent reads these facts before every response
   ANALOGY: Like a teacher's notebook about each student
     "This student is preparing for Java interviews"
     "This student struggles with dynamic programming"

   In Agno:
     `enable_user_memories=True` → enables this
     The agent automatically extracts facts from conversations

3. RAG KNOWLEDGE (Document Knowledge)
   ─────────────────────────────────────────
   WHAT: Your uploaded PDFs, notes, documents
   WHERE: Stored as embeddings in ChromaDB
   WHEN USED: Agent searches when a question might be answered
     by your documents
   ANALOGY: Like a textbook the teacher can reference

   In Agno:
     `knowledge=pdf_knowledge_base` → provides the documents
     `search_knowledge=True` → agent can search them

How they work TOGETHER:
─────────────────────────
  User: "I'm preparing for Java interviews"
  → Agent Memory saves: "User is preparing for Java"

  User: "Explain polymorphism"
  → Agent Memory recalls: "User focuses on Java"
  → RAG searches PDFs for "polymorphism"
  → History shows previous messages for context
  → Agent answers with Java-specific polymorphism examples
     using your notes + its own knowledge


🧠 CONCEPT: What is SqliteDb?
──────────────────────────────
SqliteDb is Agno's storage backend that uses SQLite — a
lightweight database stored as a single file on your disk.

No server needed! No setup! Just point to a file path.

It stores:
  - Session data (conversation history per session)
  - User memories (persistent facts about the user)
  - Run metadata (agent configuration, timestamps, etc.)
============================================================
"""

import os
from agno.db.sqlite import SqliteDb

# ──────────────────────────────────────────────────────────
# PATH CONFIGURATION
# ──────────────────────────────────────────────────────────

# Directory where this file lives (database/)
_DB_DIR = os.path.dirname(os.path.abspath(__file__))

# SQLite database file path
DB_FILE = os.path.join(_DB_DIR, "placement_copilot.db")


# ──────────────────────────────────────────────────────────
# SQLITE STORAGE
# ──────────────────────────────────────────────────────────
# This creates the SQLite storage backend.
#
# `db_file`: Path to the SQLite database file.
#   If the file doesn't exist, it will be created automatically.
#   All sessions, memories, and metadata are stored here.
#
# Why SqliteStorage?
# → It's the simplest storage option in Agno
# → No external database server needed
# → Data persists across restarts (it's just a file)
# → Perfect for learning and local development
# → For production, you'd switch to PostgreSQL
# ──────────────────────────────────────────────────────────

sqlite_storage = SqliteDb(
    db_file=DB_FILE,
)


# ──────────────────────────────────────────────────────────
# HELPER FUNCTION
# ──────────────────────────────────────────────────────────

def get_storage() -> SqliteDb:
    """
    Returns the configured SQLite storage backend.

    This is used by:
    - The agent (for session history + user memories)
    - The Playground UI (for session management)
    """
    return sqlite_storage
