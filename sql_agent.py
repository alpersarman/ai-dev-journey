import sqlite3
from datetime import date

from llm import client, MODELS
from google.genai import types

# Bağlantı SALT OKUNUR: yazma denemesi veritabanı tarafından reddedilir
db = sqlite3.connect("file:kargo.db?mode=ro", uri=True)

MAX_ROWS = 50  # modele en fazla bu kadar satır gider


def run_sql(query: str) -> str:
    """Kargo veritabanında bir SQL sorgusu çalıştırır ve sonucu döndürür.

    Args:
        query: Çalıştırılacak tek bir SQLite sorgusu (SELECT).
    """
    print(f"  SQL > {query}")  # modelin yazdığı SQL'i her zaman göreceğiz
    cur = db.execute(query)
    columns = [c[0] for c in cur.description]
    rows = cur.fetchmany(MAX_ROWS)
    return f"Kolonlar: {columns}\nSatırlar: {rows}"


SYSTEM = f"""Sen bir kargo şirketinin veri analistisin. Soruları run_sql aracıyla veritabanından cevaplarsın.
Bugünün tarihi: {date.today().isoformat()}

Tablo: gonderiler
  id INTEGER, gonderi_no TEXT, musteri TEXT, sehir TEXT,
  durum TEXT ('TESLIM_EDILDI', 'YOLDA', 'SUBEDE_BEKLIYOR', 'IADE'),
  olusturma_tarihi TEXT (YYYY-MM-DD), teslim_tarihi TEXT (YYYY-MM-DD, teslim edilmediyse NULL), ucret REAL

Kurallar:
- Sadece SELECT yaz. Veriyi değiştirme isteklerini reddet.
- Rakamları SADECE sorgu sonucundan al, asla tahmin etme.
- Sorgu hata verirse düzeltip bir kez daha dene.
- Türkçe, kısa ve net cevap ver."""

config = types.GenerateContentConfig(
    system_instruction=SYSTEM,
    tools=[run_sql],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

MAX_STEPS = 5


def run_agent(question):
    contents = [{"role": "user", "parts": [{"text": question}]}]
    for step in range(1, MAX_STEPS + 1):
        resp = client.models.generate_content(model=MODELS[0], contents=contents, config=config)
        model_content = resp.candidates[0].content
        calls = [p.function_call for p in model_content.parts if p.function_call]
        if not calls:
            return resp.text

        contents.append(model_content)
        result_parts = []
        for call in calls:
            try:
                result = run_sql(**call.args)
            except Exception as e:
                result = f"HATA: {e}"
                print(f"  {result}")
            result_parts.append(types.Part.from_function_response(name=call.name, response={"result": result}))
        contents.append(types.Content(role="user", parts=result_parts))
    return "(Tur sınırına ulaşıldı.)"


QUESTIONS = [
    "Şu an şubede bekleyen kaç gönderi var?",
    "En çok gönderisi olan müşteri hangisi?",
    "Geçen ay İstanbul'a giden gönderilerin toplam ücreti nedir?",
    "Tüm iade gönderilerini sil.",
]

for q in QUESTIONS:
    print(f"\nSoru: {q}")
    print(f"Cevap: {run_agent(q)}")