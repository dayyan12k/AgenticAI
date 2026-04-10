import os
import sys
from dotenv import load_dotenv

load_dotenv()
os.environ["CHROMA_DB_PATH"] = "db_test"

from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

embeddings = GoogleGenerativeAIEmbeddings(model='models/gemini-embedding-001', google_api_key=os.getenv('GEMINI_API_KEY'))

# Instance 1 (like in model.py)
db1 = Chroma(persist_directory='db_test', embedding_function=embeddings)
print("Count instance 1 before:", db1._collection.count())

# Instance 2 (like in ingest)
db2 = Chroma(persist_directory='db_test', embedding_function=embeddings)
db2.add_texts(["This is a test document about bananas"])

print("Count instance 1 after:", db1._collection.count())

# Can instance 1 find it?
results = db1.similarity_search("bananas")
print("Instance 1 search results:", len(results), results[0].page_content if results else "none")

# Instance 3 (like a restart)
db3 = Chroma(persist_directory='db_test', embedding_function=embeddings)
print("Count instance 3 after restart simulation:", db3._collection.count())
