import time

from llm import client, MODELS
from google.genai import types

PROMPT = "Bir kargo şirketinin kuruluş hikâyesini anlatan 600 kelimelik bir öykü yaz."

start = time.perf_counter()
stream = client.models.generate_content_stream(
    model=MODELS[0],
    contents=PROMPT,
    config=types.GenerateContentConfig(max_output_tokens=800),
)

for i, chunk in enumerate(stream):
    elapsed = time.perf_counter() - start
    print(f"[parça {i + 1}: {elapsed:.2f}. saniyede geldi, {len(chunk.text or '')} karakter]")