"""
============================================================
STAGE 2: Knowledge Loading Script
============================================================

This script loads all PDFs from knowledge/documents/ into ChromaDB.

Usage:
    python scripts/load_knowledge.py

What happens when you run this:
  1. Scans knowledge/documents/ for PDF files
  2. For each PDF:
     a. Extracts text using PDFReader
     b. Splits text into chunks (~500 characters each)
     c. Converts each chunk to a 384-dim vector via SentenceTransformerEmbedder
     d. Stores the vector + original text in ChromaDB
  3. ChromaDB saves everything to knowledge/vector_db/

After running this script, the agent can search your PDFs
to answer questions using RAG.

NOTE: You only need to run this once per PDF. If you add new
PDFs, run it again — it will only process new/changed documents
(thanks to `recreate=False`).
============================================================
"""

import os
import sys

# ── Fix Windows terminal encoding ──
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# ── Ensure we can import from project root ──
# When running `python scripts/load_knowledge.py`, Python's
# working directory might not include the project root.
# We add it explicitly so imports like `knowledge.pdf_knowledge` work.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

# ── Load environment variables ──
from dotenv import load_dotenv
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

from knowledge.pdf_knowledge import get_knowledge_base, DOCUMENTS_PATH


def main():
    """Load all PDFs from the documents folder into ChromaDB."""

    print("=" * 60)
    print("📚 PLACEMENT COPILOT — Knowledge Loader")
    print("=" * 60)
    print()

    # ── Check for PDFs ──
    pdf_files = [f for f in os.listdir(DOCUMENTS_PATH) if f.endswith(".pdf")]

    if not pdf_files:
        print(f"⚠️  No PDF files found in: {DOCUMENTS_PATH}")
        print()
        print("To add study material:")
        print(f"  1. Copy your PDFs to: {DOCUMENTS_PATH}")
        print("  2. Run this script again")
        print()
        print("Supported files: DSA notes, DBMS notes, OS notes,")
        print("interview prep PDFs, resume, project docs, etc.")
        return

    print(f"📁 Found {len(pdf_files)} PDF(s) in {DOCUMENTS_PATH}:")
    for f in pdf_files:
        size_mb = os.path.getsize(os.path.join(DOCUMENTS_PATH, f)) / (1024 * 1024)
        print(f"   📄 {f} ({size_mb:.1f} MB)")
    print()

    # ── Load into ChromaDB ──
    print("🔄 Loading PDFs into knowledge base...")
    print("   (This may take a moment for large files)")
    print()

    kb = get_knowledge_base()

    # `insert()` processes all PDFs in the configured path:
    #   1. Extract text from each PDF
    #   2. Chunk the text
    #   3. Generate embeddings via Gemini
    #   4. Store in ChromaDB
    #
    # `upsert=True` means:
    #   - If a document already exists, UPDATE it
    #   - Prevents duplicate entries
    kb.insert(path=DOCUMENTS_PATH, upsert=True)

    print()
    print("✅ Knowledge base loaded successfully!")
    print()
    print("Your agent can now answer questions using these documents.")
    print("Try: 'Explain normalization according to my notes'")
    print("=" * 60)


if __name__ == "__main__":
    main()
