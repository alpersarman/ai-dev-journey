import json

from llm import client

EMBED_MODEL = "gemini-embedding-001"

with open("kb.txt", "r", encoding="utf-8") as file:
    document = file.read()

chunks = [
    part.strip()
    for part in document.split("## ")
    if part.strip()
]

resp = client.models.embed_content(
    model=EMBED_MODEL,
    contents=chunks
)

records = []

for i, (chunk, embedding) in enumerate(
    zip(chunks, resp.embeddings)
):
    records.append({
        "id": i,
        "text": chunk,
        "vector": embedding.values
    })

with open("vector_store.json", "w", encoding="utf-8") as file:
    json.dump(records, file, ensure_ascii=False)

print(f"{len(records)} parça kaydedildi.")