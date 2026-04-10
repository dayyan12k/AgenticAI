import os
import sys
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()
try:
    embeddings = GoogleGenerativeAIEmbeddings(model='models/gemini-embedding-001', google_api_key=os.getenv('GEMINI_API_KEY'))
    db = Chroma(persist_directory='db', embedding_function=embeddings)
    with open('db_out.txt', 'w') as f:
        f.write('Count: ' + str(db._collection.count()))
except Exception as e:
    with open('db_out.txt', 'w') as f:
        f.write('Error: ' + str(e))
