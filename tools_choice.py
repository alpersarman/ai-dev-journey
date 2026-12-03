from llm import client, MODELS
from google.genai import types

WEATHER = {"istanbul": "8°C, yağmurlu", "ankara": "2°C, karlı"}
SHIPMENTS = {
    "12345": "Şubede bekliyor, 5 gündür dağıtıma çıkmadı",
    "67890": "Teslim edildi",
}


def get_weather(city: str) -> str:
    """Verilen şehrin güncel hava durumunu döndürür.

    Args:
        city: Şehir adı, örneğin "Istanbul" veya "Ankara".
    """
    return WEATHER.get(city.lower(), "bu şehir için veri yok")


def get_shipment_status(shipment_no: str) -> str:
    """Gönderi numarasına göre kargonun güncel durumunu döndürür.

    Args:
        shipment_no: Gönderi numarası, sadece rakamlardan oluşur. Örneğin "12345".
    """
    return SHIPMENTS.get(shipment_no, "bu numarayla gönderi bulunamadı")


TOOLS = {"get_weather": get_weather, "get_shipment_status": get_shipment_status}

config = types.GenerateContentConfig(
    tools=list(TOOLS.values()),
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

QUESTIONS = [
    "12345 numaralı gönderim nerede?",
    "Ankara'da hava nasıl?",
    "REST API nedir, tek cümleyle anlat.",
    "12345 numaralı gönderi ve İstanbul'daki hava durumu nedir?",
    "99999 numaralı gönderim nerede?",
]

for question in QUESTIONS:
    print(f"\nSoru: {question}")
    contents = [{"role": "user", "parts": [{"text": question}]}]
    resp = client.models.generate_content(model=MODELS[0], contents=contents, config=config)

    calls = [p.function_call for p in resp.candidates[0].content.parts if p.function_call]
    if not calls:
        print(f"  Araç çağrılmadı. Cevap: {resp.text}")
        continue

    for call in calls:
        print(f"  Model şunu istedi: {call.name}({dict(call.args)})")
        print(f"  Araç sonucu      : {TOOLS[call.name](**call.args)}")