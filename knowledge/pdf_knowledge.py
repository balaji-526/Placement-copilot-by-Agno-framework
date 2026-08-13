"""
============================================================
STAGE 2: PDF Knowledge Base with RAG
============================================================

🧠 CONCEPT: What is RAG (Retrieval-Augmented Generation)?
──────────────────────────────────────────────────────────────
RAG is a technique that makes LLMs answer questions using YOUR
data. Without RAG, the LLM only knows what it was trained on.
With RAG, it can reference your specific PDFs, notes, and documents.

The RAG pipeline works like this:

  PDF File
    ↓
  Text Extraction (PDFReader reads the raw text from the PDF)
    ↓
  Chunking (Split long text into smaller pieces ~500 chars each)
    ↓
  Embedding (Convert each chunk to a number-vector using Gemini)
    ↓
  Vector Storage (Store vectors in ChromaDB on your local disk)
    ↓
  --- Later, when user asks a question: ---
    ↓
  Query Embedding (Convert the question to a vector)
    ↓
  Similarity Search (Find chunks whose vectors are closest to the query)
    ↓
  Context Injection (Add those chunks to the LLM prompt)
    ↓
  Answer Generation (Gemini reads the chunks + question → answer)


🧠 CONCEPT: What are Embeddings?
──────────────────────────────────
An embedding is a list of numbers (a "vector") that represents the
MEANING of a piece of text. Similar texts have similar vectors.

  "binary search algorithm"  → [0.12, 0.85, 0.34, ...]
  "searching in sorted array" → [0.13, 0.83, 0.36, ...]  ← similar!
  "chocolate cake recipe"     → [0.91, 0.02, 0.77, ...]  ←4. **Embeddings (`SentenceTransformerEmbedder`)**:
SentenceTransformerEmbedder uses a local model to create
mathematical vectors (embeddings) representing the text chunks. 768 dimensions (768 numbers).


🧠 CONCEPT: What is ChromaDB?
──────────────────────────────────
ChromaDB is a vector database — it stores embeddings and lets you
search for similar ones quickly. Think of it as:

  Regular DB: "Give me rows WHERE name = 'John'"    (exact match)
  Vector DB:  "Give me rows SIMILAR TO this vector"  (fuzzy match)

We use ChromaDB because:
1. It runs locally (no cloud setup needed)
2. It's persistent (data survives restarts)
3. It's lightweight (perfect for learning)


🧠 CONCEPT: What is PDFKnowledgeBase?
──────────────────────────────────────────
PDFKnowledgeBase is Agno's all-in-one class that handles the
entire RAG pipeline for PDFs:
  - Uses PDFReader to extract text
  - Chunks the text automatically
  - Creates embeddings using your chosen embedder
  - Stores everything in your chosen vector database

You just point it at a folder of PDFs, and it does the rest.


🧠 CONCEPT: Agentic RAG vs Traditional RAG
──────────────────────────────────────────────
Traditional RAG: ALWAYS searches the vector DB for every question,
  even if the answer doesn't need external documents.
  → Wastes tokens and can inject irrelevant context.

Agentic RAG: The agent DECIDES whether to search the vector DB.
  It treats the knowledge base as a "tool" it can choose to use.
  → More efficient, better answers.

Agno uses Agentic RAG by default when you set `search_knowledge=True`.
The agent will search ONLY when it thinks the knowledge base might help.
============================================================
"""

import os
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.reader.pdf_reader import PDFReader
from agno.vectordb.chroma import ChromaDb
from agno.knowledge.embedder.sentence_transformer import SentenceTransformerEmbedder

# ── Import storage for content tracking (Stage 8 fix) ──
from database.storage import get_storage
# ──────────────────────────────────────────────────────────
# PATH CONFIGURATION
# ──────────────────────────────────────────────────────────
# We use paths relative to this file's location so the
# project works regardless of where it's run from.
# ──────────────────────────────────────────────────────────

# Directory where this file lives (knowledge/)
_KNOWLEDGE_DIR = os.path.dirname(os.path.abspath(__file__))

# Where user drops their PDFs (knowledge/documents/)
DOCUMENTS_PATH = os.path.join(_KNOWLEDGE_DIR, "documents")

# Where ChromaDB stores its data (knowledge/vector_db/)
VECTOR_DB_PATH = os.path.join(_KNOWLEDGE_DIR, "vector_db")


# ──────────────────────────────────────────────────────────
# SENTENCE TRANSFORMER EMBEDDER
# ──────────────────────────────────────────────────────────
# This converts text into number-vectors (embeddings).
#
# Parameters:
#   model_name: The local HuggingFace model to use.
#       "all-MiniLM-L6-v2" is a good default (fast, small).
#
# Runs entirely locally and doesn't use any API keys or limits.
# ──────────────────────────────────────────────────────────

local_embedder = SentenceTransformerEmbedder(
    id="sentence-transformers/all-MiniLM-L6-v2",
    dimensions=384
)


# ──────────────────────────────────────────────────────────
# CHROMADB VECTOR DATABASE
# ──────────────────────────────────────────────────────────
# This stores and searches embeddings on your local disk.
#
# Parameters:
#   collection: A name for this group of vectors (like a table name)
#   path: Where to save the database files on disk
#   persistent_client: If True, data survives when you restart
#   embedder: The embedder to use for converting text to vectors
#
# ChromaDB will create the directory automatically if it
# doesn't exist.
# ──────────────────────────────────────────────────────────

chroma_db = ChromaDb(
    collection="placement_docs",
    path=VECTOR_DB_PATH,
    persistent_client=True,
    embedder=local_embedder,
)


# ──────────────────────────────────────────────────────────
# KNOWLEDGE BASE
# ──────────────────────────────────────────────────────────
# This is the all-in-one RAG component that:
#   1. Reads PDFs from the `path` directory
#   2. Extracts text using PDFReader
#   3. Chunks the text into smaller pieces
#   4. Converts chunks to embeddings via the embedder
#   5. Stores everything in ChromaDB
#
# Parameters:
#   vector_db: Where to store the embeddings
#   contents_db: Where to track uploaded content metadata
#     - CRITICAL: Without this, AgentOS ignores the knowledge
#       base entirely. Uploaded PDFs won't be tracked and will
#       be "forgotten" across sessions.
#   reader: How to read the PDFs
#     - chunk=True: Split text into smaller pieces (important!)
#       Without chunking, a 100-page PDF would be ONE huge vector,
#       making similarity search useless.
#   num_documents: How many relevant chunks to retrieve per query
#     - 5 is a good balance between context and token usage
# ──────────────────────────────────────────────────────────

knowledge_base = Knowledge(
    name="Placement Knowledge",
    vector_db=chroma_db,
    contents_db=get_storage(),
    readers={"pdf": PDFReader(chunk=True)},
    max_results=5,
)

# ──────────────────────────────────────────────────────────
# HELPER FUNCTION
# ──────────────────────────────────────────────────────────

def get_knowledge_base() -> Knowledge:
    """
    Returns the configured Knowledge Base that points to our local
    documents folder and uses ChromaDb for vector storage.
    """
    return knowledge_base
