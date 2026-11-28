from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq
from qdrant_client import QdrantClient, models
from langchain_ollama import OllamaEmbeddings
from dotenv import load_dotenv
import os
load_dotenv()

CHUNK_SIZE= 400
CHUNK_OVERLAP=100
DIM=1
LLM="openai/gpt-oss-20b"
EMBED_MODEL= "nomic-embed-text:latest"
QDRANT_URL=os.getenv("QDRNT_URL")
QDRANT_API=os.getenv("QDRANT_API_KEY")

loader=PyMuPDFLoader(r"C:\Users\riddh\OneDrive\Desktop\RV\practice_Repo\Caterers_Poonam.pdf")
doc=loader.load()

splitter=RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP
)
chunks=splitter.split_documents(doc)

text=[]
for chunk in chunks:
    text.append(chunk.page_content)

embeddings=OllamaEmbeddings(model=EMBED_MODEL)
vectors=embeddings.embed_documents(text)
print(len(vectors[0]))