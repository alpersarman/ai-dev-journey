
import chromadb

from llm import client

EMBED_MODEL = "gemini-embedding-001"

# 1. Veritabanını oluştur
db = chromadb.PersistentClient(path="./chroma_db")

# 2. Collection oluştur
collection = db.get_or_create_collection(
    name="knowledge_base",
    configuration={"hnsw": {"space": "cosine"}}
)

# 3. Dokümanı oku
with open("kb.txt", "r", encoding="utf-8") as file:
    document = file.read()

# 4. Chunking
chunks = [
    part.strip()
    for part in document.split("## ")
    if part.strip()
]

# 5. Embedding
resp = client.models.embed_content(
    model=EMBED_MODEL,
    contents=chunks
)

vectors = [e.values for e in resp.embeddings]

# 6. Veritabanına kaydet
collection.upsert(
    ids=[str(i) for i in range(len(chunks))],
    documents=chunks,
    embeddings=vectors,
    metadatas=[
        {"source": "kb.txt", "title": chunk.splitlines()[0]}
        for chunk in chunks
    ]
)

print(f"Veritabanındaki kayıt sayısı: {collection.count()}")
