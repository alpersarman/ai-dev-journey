import math

from llm import client

EMBED_MODEL = "gemini-embedding-001"

SENTENCES = [
    "Kargom 5 gündür şubede bekliyor.",           # 0: gecikme
    "Gönderim hala dağıtıma çıkmadı.",            # 1: gecikme (farklı kelimelerle)
    "API'ye istek atınca 401 hatası alıyorum.",   # 2: kimlik doğrulama
    "Key'im geçersiz diyor, giriş yapamıyorum.",  # 3: kimlik doğrulama (farklı kelimelerle)
    "Muz ve elma en sevdiğim meyvelerdir.",       # 4: alakasız
]


def cosine(a, b):
    """İki vektörün benzerliği: 1'e yakın = çok benzer, 0'a yakın = alakasız."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    return dot / (norm_a * norm_b)


# Tüm cümleleri tek istekte embedding'e çevir
resp = client.models.embed_content(model=EMBED_MODEL, contents=SENTENCES)
vectors = [e.values for e in resp.embeddings]

print(f"Her cümle {len(vectors[0])} sayıdan oluşan bir vektör oldu.")
print(f"İlk cümlenin ilk 5 sayısı: {[round(v, 3) for v in vectors[0][:5]]}\n")

# Her cümle çiftinin benzerliğini yazdır
print("Benzerlik tablosu (1'e yakın = benzer):")
for i in range(len(SENTENCES)):
    for j in range(i + 1, len(SENTENCES)):
        print(f"  {i}-{j}: {cosine(vectors[i], vectors[j]):.3f}")