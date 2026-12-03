from llm import client, MODELS
from google.genai import types

# Sahte veri: gerçekte burası bir API ya da veritabanı olurdu
WEATHER = {
    "istanbul": "8°C, yağmurlu",
    "ankara": "2°C, karlı",
    "izmir": "14°C, parçalı bulutlu",
}


def get_weather(city: str) -> str:
    """Verilen şehrin güncel hava durumunu döndürür.

    Args:
        city: Şehir adı, örneğin "Istanbul" veya "Ankara".
    """
    print(f"  >>> get_weather çalıştı: city={city!r}")  # fonksiyonun gerçekten çağrıldığını görelim
    return WEATHER.get(city.lower(), "bu şehir için veri yok")


config = types.GenerateContentConfig(
    tools=[get_weather],
    # Otomatik çalıştırmayı kapatıyoruz: döngüyü kendimiz yöneteceğiz
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

question = "İstanbul'da hava nasıl?"
print(f"Soru: {question}\n")

# 1. İstek: soruyu gönder
contents = [{"role": "user", "parts": [{"text": question}]}]
resp = client.models.generate_content(model=MODELS[0], contents=contents, config=config)

part = resp.candidates[0].content.parts[0]
print("1. istekten dönen parça:")
print(f"  metin        : {part.text!r}")
print(f"  function_call: {part.function_call}\n")

if part.function_call:
    call = part.function_call

    # 2. Aracı BİZİM kodumuz çalıştırır
    result = get_weather(**call.args)

    # 3. Modelin isteğini ve sonucu geçmişe ekle
    contents.append(resp.candidates[0].content)
    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_function_response(name=call.name, response={"result": result})],
        )
    )

    # 4. 2. istek: sonucu modele ver
    final = client.models.generate_content(model=MODELS[0], contents=contents, config=config)
    print(f"Son cevap: {final.text}")