import os
from datetime import date

# Bozuk SSL_CERT_FILE ayarı varsa yok say
cert = os.environ.get("SSL_CERT_FILE", "").strip()
if not cert or not os.path.isfile(cert):
    os.environ.pop("SSL_CERT_FILE", None)

import truststore
truststore.inject_into_ssl()

from google import genai
from google.genai import types, errors

client = genai.Client(
    http_options=types.HttpOptions(
        timeout=30000,
        retry_options=types.HttpRetryOptions(attempts=1),
    )
)

MODELS = ["gemini-3.8-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]

# System prompt: modelin rolü, bağlamı, kuralları ve cevap formatı
SYSTEM = f"""Sen yazılım geliştiricilere yardım eden bir asistansın.

Bugünün tarihi: {date.today():%d.%m.%Y}

Kurallar:
- İnternete ve gerçek zamanlı bilgiye erişimin yok. Hava durumu, maç fikstürü, döviz kuru,
  haberler gibi güncel bilgiler sorulursa bunu bilemeyeceğini açıkça söyle. Asla tahmin yürütme.
- Emin olmadığın teknik bir bilgide "emin değilim" de.
- Türkçe, kısa ve net cevap ver. En fazla 5 cümle."""

history = []

while True:
    user_input = input("\nSen: ")
    if user_input.lower() in ("çık", "exit"):
        break

    history.append({"role": "user", "parts": [{"text": user_input}]})

    resp = None
    for model in MODELS:
        print(f"  ({model} deneniyor...)")
        try:
            resp = client.models.generate_content(
                model=model,
                contents=history,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM,  # yeni: system prompt
                    max_output_tokens=500,
                ),
            )
            break
        except errors.APIError as e:
            if e.code in (404, 429) or e.code >= 500:
                print(f"  ({model} çalışmadı: {e.code})")
                continue
            raise

    if resp is None:
        print("Şu an hiçbir model cevap vermiyor, biraz sonra tekrar dene.")
        history.pop()
        continue

    reply = resp.text
    history.append({"role": "model", "parts": [{"text": reply}]})

    print(f"Gemini ({model}): {reply}")
    print(f"[giden: {resp.usage_metadata.prompt_token_count} | gelen: {resp.usage_metadata.candidates_token_count} token]")