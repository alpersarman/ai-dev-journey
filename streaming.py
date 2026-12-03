import time

from llm import client, MODELS, generate
from google.genai import types, errors

PROMPT = "Bir kargo şirketinin kuruluş hikâyesini anlatan 600 kelimelik bir öykü yaz."


def stream_with_fallback():
    """Streaming ile cevap alır. Modeli, ilk yazının gelme süresini ve toplam süreyi döndürür."""
    config = types.GenerateContentConfig(max_output_tokens=800)
    for model in MODELS:
        try:
            start = time.perf_counter()
            first_chunk_time = None
            last_chunk = None

            for chunk in client.models.generate_content_stream(model=model, contents=PROMPT, config=config):
                if first_chunk_time is None:
                    first_chunk_time = time.perf_counter() - start
                print(chunk.text or "", end="", flush=True)  # parçayı geldiği anda yazdır
                last_chunk = chunk

            total = time.perf_counter() - start
            return model, first_chunk_time, total, last_chunk
        except errors.APIError as e:
            if e.code in (404, 429) or e.code >= 500:
                print(f"  ({model} çalışmadı: {e.code})")
                continue
            raise
    return None


# ---------- 1. Normal istek ----------
print("===== Normal istek =====")
start = time.perf_counter()
resp = generate(PROMPT, max_tokens=800)
total = time.perf_counter() - start
print(resp.text if resp else "(cevap yok)")
print(f"\n[ilk yazı: {total:.1f} sn | toplam: {total:.1f} sn]")

# ---------- 2. Streaming ----------
print("\n===== Streaming =====")
result = stream_with_fallback()
if result:
    model, first, total, last = result
    print(f"\n\n[model: {model} | ilk yazı: {first:.1f} sn | toplam: {total:.1f} sn]")
    if last and last.usage_metadata:
        print(f"[token: {last.usage_metadata.candidates_token_count}]")
else:
    print("(cevap yok)")