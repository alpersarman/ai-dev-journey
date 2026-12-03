import os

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

# Şimdilik yoğun olmayan Lite modeller önde
MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.8-flash"]


def generate(contents, system=None, max_tokens=500, temperature=None, schema=None):
    """Modelleri sırayla dener, ilk cevap verenin sonucunu döndürür. Hiçbiri cevap vermezse None döner."""
    config = types.GenerateContentConfig(
        system_instruction=system,
        max_output_tokens=max_tokens,
        temperature=temperature,
    )
    if schema is not None:
        # Structured output: cevap bu şemaya uyan JSON olmak zorunda
        config.response_mime_type = "application/json"
        config.response_schema = schema

    for model in MODELS:
        try:
            return client.models.generate_content(model=model, contents=contents, config=config)
        except errors.APIError as e:
            if e.code in (404, 429) or e.code >= 500:
                print(f"  ({model} çalışmadı: {e.code})")
                continue
            raise
    return None