import os
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import CharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import gdown

# -----------------------------
# Step 1: Download .env from Drive (only if not already present)
# -----------------------------
if not os.path.exists(".env"):
    file_id = "1S_FSo63PjczHR5p-2PEsdzd4JTqp5yV_"
    url = f"https://drive.google.com/uc?export=download&id={file_id}"
    gdown.download(url, ".env", quiet=False)

# -----------------------------
# Step 2: Load environment variables
# -----------------------------
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "db")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")

# -----------------------------
# Step 3: Create sample documents
# -----------------------------
documents = [
    Document(page_content="Meeting notes: Discussed project X deliverables."),
    Document(page_content="Reminder: Submit assignment tomorrow at 5 PM."),
    Document(page_content="Make the Inspire award project"),
]

# -----------------------------
# Step 4: Split text into chunks
# -----------------------------
text_splitter = CharacterTextSplitter(
    chunk_size=200,
    chunk_overlap=50
)
docs = text_splitter.split_documents(documents)

# -----------------------------
# Step 5: Create Gemini embeddings
# -----------------------------
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=GEMINI_API_KEY
)

# -----------------------------
# Step 6: Store in Chroma DB
# -----------------------------
vector_db = Chroma.from_documents(
    docs,
    embedding=embeddings,
    persist_directory=CHROMA_DB_PATH
)
print("[OK] Vector database created successfully!")
