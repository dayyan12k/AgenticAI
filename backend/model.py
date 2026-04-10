import os
import gdown
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.chains import RetrievalQA

# -----------------------------
# Download .env (only if not already present)
# -----------------------------
if not os.path.exists(".env"):
    file_id = "1S_FSo63PjczHR5p-2PEsdzd4JTqp5yV_"
    url = f"https://drive.google.com/uc?export=download&id={file_id}"
    gdown.download(url, ".env", quiet=False)

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "db")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found")

# -----------------------------
# Embeddings
# -----------------------------
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=GEMINI_API_KEY
)

# -----------------------------
# Load Chroma DB
# -----------------------------
vectordb = Chroma(
    persist_directory=CHROMA_DB_PATH,
    embedding_function=embeddings
)
retriever = vectordb.as_retriever()

# -----------------------------
# Gemini Model
# -----------------------------
llm = ChatGoogleGenerativeAI(
    model="gemini-flash-latest",
    google_api_key=GEMINI_API_KEY,
    temperature=0.5
)

# -----------------------------
# QA Chain
# -----------------------------
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=retriever,
    chain_type="stuff"
)

# -----------------------------
# Response function
# -----------------------------
def get_response(query):
    result = qa_chain.invoke({"query": query})
    return result["result"]
