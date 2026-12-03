from llm import generate

# Daha açık uçlu bir görev: tek bir "en olası" cevabı yok
PROMPT = "Bir kargo şirketi için yaratıcı ve sıra dışı bir isim öner. Sadece ismi yaz."


def msg(role, text):
    return {"role": role, "parts": [{"text": text}]}


for temp in (0.0, 1.0, 2.0):
    print(f"\n===== Temperature: {temp} =====")
    for i in range(5):
        resp = generate([msg("user", PROMPT)], max_tokens=30, temperature=temp)
        if resp and resp.text:
            # Hangi modelin cevap verdiğini de yazdırıyoruz
            print(f"  {i + 1}. [{resp.model_version}] {resp.text.strip()}")
        else:
            print(f"  {i + 1}. (cevap yok)")