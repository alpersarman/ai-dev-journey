from llm import client, MODELS
from google.genai import types

SHIPMENTS = {
    "12345": "Şubede bekliyor, 5 gündür dağıtıma çıkmadı",
    "67890": "Teslim edildi",
}
WEATHER = {"istanbul": "8°C, yağmurlu", "ankara": "2°C, karlı"}


def get_shipment_status(shipment_no: str) -> str:
    """Gönderi numarasına göre kargonun güncel durumunu döndürür.

    Args:
        shipment_no: Gönderi numarası, sadece rakamlardan oluşur. Örneğin "12345".
    """
    if shipment_no == "12345":
        raise ConnectionError("Veritabanına bağlanılamadı")
    
    return SHIPMENTS.get(shipment_no, "bu numarayla gönderi bulunamadı")


def get_weather(city: str) -> str:
    """Verilen şehrin güncel hava durumunu döndürür.

    Args:
        city: Şehir adı, örneğin "Istanbul" veya "Ankara".
    """
    return WEATHER.get(city.lower(), "bu şehir için veri yok")


TOOLS = {"get_shipment_status": get_shipment_status, "get_weather": get_weather}

SYSTEM = """Sen bir kargo şirketinin destek asistanısın.
Gönderi ve hava durumu bilgisini SADECE araçlardan al. Araç "bulunamadı" ya da "veri yok" derse
bunu kullanıcıya aynen ilet; asla tahmin yürütme veya bilgi uydurma.
Türkçe, kısa ve net cevap ver."""

config = types.GenerateContentConfig(
    system_instruction=SYSTEM,
    tools=list(TOOLS.values()),
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

MAX_STEPS = 5  # sonsuz döngüye karşı tur sınırı


def run_agent(question):
    contents = [{"role": "user", "parts": [{"text": question}]}]

    for step in range(1, MAX_STEPS + 1):
        resp = client.models.generate_content(model=MODELS[0], contents=contents, config=config)
        model_content = resp.candidates[0].content
        calls = [p.function_call for p in model_content.parts if p.function_call]

        # Araç istemediyse cevap hazır
        if not calls:
            return resp.text

        # Modelin isteğini geçmişe ekle
        contents.append(model_content)

        # Her istenen aracı çalıştır, sonuçları tek mesajda geri ver
        result_parts = []
        for call in calls:
            print(f"  [tur {step}] {call.name}({dict(call.args)})")
            func = TOOLS.get(call.name)
            if func is None:
                result = f"HATA: '{call.name}' adında bir araç yok."
            else:
                try:
                    result = func(**call.args)
                except Exception as e:
                    result = f"HATA: araç çalışırken sorun oluştu: {e}"
            print(f"           → {result}")
            result_parts.append(types.Part.from_function_response(name=call.name, response={"result": result}))

        contents.append(types.Content(role="user", parts=result_parts))

    return "(Tur sınırına ulaşıldı, cevap üretilemedi.)"


QUESTIONS = [
    "12345 numaralı gönderim gecikmiş mi, İstanbul'da hava nasıl?",
    "12345 numaralı gönderim nerede?",
    "Mars'ta hava nasıl?",
]

for q in QUESTIONS:
    print(f"\nSoru: {q}")
    print(f"Cevap: {run_agent(q)}")