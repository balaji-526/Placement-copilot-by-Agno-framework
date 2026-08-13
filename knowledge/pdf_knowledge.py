import os
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.reader.pdf_reader import PDFReader
from agno.vectordb.chroma import ChromaDb
from agno.knowledge.embedder.sentence_transformer import SentenceTransformerEmbedder

from database.storage import get_storage


_KNOWLEDGE_DIR = os.path.dirname(os.path.abspath(__file__))


DOCUMENTS_PATH = os.path.join(_KNOWLEDGE_DIR, "documents")


VECTOR_DB_PATH = os.path.join(_KNOWLEDGE_DIR, "vector_db")

local_embedder = SentenceTransformerEmbedder(
    id="sentence-transformers/all-MiniLM-L6-v2",
    dimensions=384
)

chroma_db = ChromaDb(
    collection="placement_docs",
    path=VECTOR_DB_PATH,
    persistent_client=True,
    embedder=local_embedder,
)

knowledge_base = Knowledge(
    name="Placement Knowledge",
    vector_db=chroma_db,
    contents_db=get_storage(),
    readers={"pdf": PDFReader(chunk=True)},
    max_results=5,
)

def get_knowledge_base() -> Knowledge:
    """
    Returns the configured Knowledge Base that points to our local
    documents folder and uses ChromaDb for vector storage.
    """
    return knowledge_base
