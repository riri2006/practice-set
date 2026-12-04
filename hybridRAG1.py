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
DIM=768
LLM="openai/gpt-oss-20b"
EMBED_MODEL= "nomic-embed-text:latest"
QDRANT_URL=os.getenv("QDRNT_URL")
QDRANT_API=os.getenv("QDRANT_API_KEY")
COLLECTION="hybrid_prac_1"

loader=PyMuPDFLoader(r"C:\Users\riddh\OneDrive\Desktop\RV\practice_Repo\Caterers_Poonam.pdf")
doc=loader.load()

llm=ChatGroq(model=LLM)

qdr=QdrantClient(
    url= QDRANT_URL,
    api=QDRANT_API
)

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

if not qdr.collection_exists(collection_name=COLLECTION):
    qdr.create_collection(
        collection_name=COLLECTION,
        vectors_config={
            "dense":models.VectorParams(
            size=DIM,
            distance=models.Distance.COSINE)
        },
        sparse_vectors_config={
            "bm25":models.SparseVectorParams(
            modifier=models.Modifier.IDF)
        }
    )

points=[]

for i , vect in enumerate(vectors):
    payld={**chunks[i].metadata,
           "text":text[i]}
    point=models.PointStruct(
        id=i,
        vector={
            "dense":vect,
            "bm25":models.Document(text=text[i],model="Qdrant/bm25")
        },
        payload=payld
    )
    points.append(point)
qdr.upsert(collection_name=COLLECTION,points=points)