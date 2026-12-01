import truststore
truststore.inject_into_ssl()

from google import genai

client = genai.Client()

# Key'inin erişebildiği modelleri listeliyoruz.
# Sadece metin üretebilenleri (generateContent) yazdırıyoruz.
for m in client.models.list():
    if "generateContent" in (m.supported_actions or []):
        print(m.name)