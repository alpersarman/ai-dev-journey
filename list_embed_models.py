from llm import client

# Key'inin erişebildiği, embedding üretebilen modelleri listeliyoruz
for m in client.models.list():
    if "embedContent" in (m.supported_actions or []):
        print(m.name)