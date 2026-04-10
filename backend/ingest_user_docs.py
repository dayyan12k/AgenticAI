import os
import io
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import CharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "db")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")

# -----------------------------
# Embeddings (shared config)
# -----------------------------
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=GEMINI_API_KEY
)

# -----------------------------
# Internal: chunk text and add to ChromaDB
# -----------------------------
def _chunk_and_store(text: str, source: str) -> int:
    """Split text into chunks and add them to the vector store. Returns chunk count."""
    splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    docs = splitter.split_documents([
        Document(page_content=text, metadata={"source": source})
    ])
    if not docs:
        return 0
    vectordb = Chroma(
        persist_directory=CHROMA_DB_PATH,
        embedding_function=embeddings
    )
    vectordb.add_documents(docs)
    return len(docs)


# -----------------------------
# Public: ingest plain text / notes
# -----------------------------
def ingest_text(text: str, source: str = "user_text") -> int:
    """
    Ingest plain text or notes into the vector store.

    Args:
        text:   The raw text content to store.
        source: A label/title to tag the document (e.g. 'lecture_notes').

    Returns:
        Number of chunks stored.
    """
    text = text.strip()
    if not text:
        raise ValueError("Text content cannot be empty.")
    return _chunk_and_store(text, source)


# -----------------------------
# Public: ingest a PDF (as raw bytes)
# -----------------------------
def ingest_pdf_bytes(pdf_bytes: bytes, filename: str) -> int:
    """
    Extract text from a PDF and ingest it into the vector store.

    Args:
        pdf_bytes: Raw bytes of the PDF file.
        filename:  Original filename, used as the document source label.

    Returns:
        Number of chunks stored.

    Raises:
        ImportError: if pypdf is not installed.
        ValueError:  if no text could be extracted (e.g. scanned image PDF).
    """
    try:
        import pypdf
    except ImportError:
        raise ImportError(
            "pypdf is required for PDF ingestion. "
            "Install it with: pip install pypdf"
        )

    reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
    pages_text = [page.extract_text() or "" for page in reader.pages]
    full_text = "\n".join(pages_text).strip()

    if not full_text:
        raise ValueError(
            "Could not extract any text from the PDF. "
            "It may be a scanned/image-based PDF."
        )

    return _chunk_and_store(full_text, filename)

