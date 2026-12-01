using System.Net.Http.Json;
using System.Text.Json;

var http = new HttpClient();
http.DefaultRequestHeaders.Add("x-goog-api-key", Environment.GetEnvironmentVariable("GEMINI_API_KEY"));

var model = "gemini-3.5-flash-lite"; // Flash modelleri yoğun olduğu için Lite ile başlıyoruz
var url = $"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent";

var body = new
{
    contents = new[] { new { role = "user", parts = new[] { new { text = "REST API'yi 3 cümlede anlat." } } } },
    generationConfig = new { maxOutputTokens = 1000 }
};

var res = await http.PostAsJsonAsync(url, body);
var json = await res.Content.ReadAsStringAsync();

Console.WriteLine($"HTTP durum kodu: {(int)res.StatusCode}");
Console.WriteLine(json); // önce ham cevabın tamamını incele

if (res.IsSuccessStatusCode)
{
    var root = JsonDocument.Parse(json).RootElement;
    var text = root.GetProperty("candidates")[0].GetProperty("content").GetProperty("parts")[0].GetProperty("text");
    Console.WriteLine("\n--- Cevap ---");
    Console.WriteLine(text);
}