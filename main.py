import truststore
truststore.inject_into_ssl()

from google import genai
from google.genai import types, errors

client = genai.Client(
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(attempts=1)
    )
)

# Sırayla denenecek modeller: ilki çalışmazsa ikincisine geçer
MODELS = ["gemini-3.8-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]

resp = None
for model in MODELS:
    try:
        resp = client.models.generate_content(
            model=model,
            contents="Explain REST API in 3 sentences using a cargo company example.",
            config=types.GenerateContentConfig(max_output_tokens=1000),
        )
        print("Kullanılan model:", model)
        break  # cevap geldi, döngüden çık
    except errors.APIError as e:
        print(f"{model} çalışmadı ({e.code}), sıradakine geçiliyor...")

if resp is None:
    print("Hiçbir model cevap vermedi. Birkaç dakika sonra tekrar dene.")
else:
    print(resp.text)
    print("Durma sebebi:", resp.candidates[0].finish_reason)
    print("Token:", resp.usage_metadata)