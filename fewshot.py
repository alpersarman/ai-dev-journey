from llm import generate  # kendi yazdığımız dosyadan fonksiyonu alıyoruz

SYSTEM = """Destek talebini sınıflandır.
Sadece şu kategorilerden birini yaz: KIMLIK_DOGRULAMA, VERI_HATASI, GECIKME, DIGER.
Başka hiçbir şey yazma."""

# Örnek talepler ve doğru kategorileri (few-shot için)
EXAMPLES = [
    ("API 401 dönüyor, dün çalışıyordu.", "KIMLIK_DOGRULAMA"),
    ("Gönderide alıcı ilçesi boş geliyor.", "VERI_HATASI"),
    ("Kargom 5 gündür şubede bekliyor.", "GECIKME"),
    ("Fatura adresimi nasıl değiştirebilirim?", "DIGER"),
]

# Modelin daha önce görmediği yeni talepler
TICKETS = [
    "IP adresimiz değişti, istekler reddediliyor.",
    "Barkod numarası sistemde yanlış görünüyor.",
    "Teslimat 3 gündür dağıtıma çıkmadı.",
    "Entegrasyon dokümanının güncel linki nedir?",
]


def msg(role, text):
    return {"role": role, "parts": [{"text": text}]}


def zero_shot(ticket):
    # Sadece talebin kendisi, örnek yok
    return [msg("user", ticket)]


def few_shot(ticket):
    # Önce sahte örnek konuşma, en sonda asıl talep
    messages = []
    for question, answer in EXAMPLES:
        messages.append(msg("user", question))
        messages.append(msg("model", answer))
    messages.append(msg("user", ticket))
    return messages


for ticket in TICKETS:
    print(f"\nTalep: {ticket}")

    z = generate(zero_shot(ticket), system=SYSTEM)
    print("  Zero-shot:", z.text.strip() if z else "(cevap yok)")

    f = generate(few_shot(ticket), system=SYSTEM, max_tokens=20)
    print("  Few-shot :", f.text.strip() if f else "(cevap yok)")