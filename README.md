# Akıllı SSS Asistanı (RAG Tabanlı Web Sohbet Uygulaması)

İşletmelerin yalnızca **kendi resmi bilgi bankasına** dayanarak 7/24 anında yanıt veren, bilgi uydurmayan (halüsinasyon korumalı) hafif bir yapay zekâ asistanıdır. Örnek senaryo olarak bir diş kliniği verisiyle hazırlanmıştır; tek bir metin dosyasını (`bilgi_bankasi.txt`) değiştirerek klinik, güzellik merkezi, kurs, oto servis veya e-ticaret mağazalarına dakikalar içinde uyarlanabilir.

![Klinik Asistanı Demo Ekranı](demo.png)

## İşletmelere Sağladığı Avantajlar

- **Sıfır Uydurma (Halüsinasyon Koruması):** Cevap bilgi bankasında yer almıyorsa model tahmin yürütmez; müşteriyi doğrudan telefon/WhatsApp hattına yönlendirir.
- **Kod Bilmeden Güncelleme:** Çalışma saatleri, kampanyalar veya kurallar yalnızca `bilgi_bankasi.txt` dosyasında düzenlenir.
- **Düşük API Maliyeti:** Parçalanan metinlerin vektörleri `vektor_onbellek.json` dosyasında önbelleklenir; yalnızca yeni eklenen veya değişen paragraflar embedding API'sine gönderilir.
- **Hazır Web Arayüzü:** Hızlı soru butonları ve mobil uyumlu sade sohbet ekranıyla doğrudan tarayıcıda çalışır.

## Mimari ve Teknolojiler

- **Backend:** Python, FastAPI, Uvicorn, Pydantic (`app.py`)
- **RAG Motoru:** Google GenAI SDK — `gemini-embedding-001` (vektörleme) ve `gemini-3.5-flash-lite` (yanıt üretimi), kosinüs benzerliği ve JSON önbellekleme (`rag_motoru.py`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (`fetch` API, XSS korumalı `textContent` render) (`static/index.html`)

```text
p1-sss-asistani/
├── app.py                # FastAPI sunucusu (GET / ve POST /sor)
├── rag_motoru.py         # Parçalama, vektör önbellekleme ve yanıt üretimi
├── bilgi_bankasi.txt     # Örnek işletme SSS verisi (UTF-8, boş satırla ayrılmış)
├── static/
│   └── index.html        # Sohbet arayüzü
├── .env.example          # API anahtarı şablonu
├── requirements.txt      # Python bağımlılıkları
└── demo.png              # Örnek çalışma ekran görüntüsü
```

## Kurulum ve Çalıştırma

1. **Depoyu klonlayın ve klasöre girin:**
   ```bash
   git clone [https://github.com/elif-umut/p1-sss-asistani.git](https://github.com/elif-umut/p1-sss-asistani.git)
   cd p1-sss-asistani
   ```

2. **Sanal ortam oluşturup bağımlılıkları yükleyin (Windows):**
   ```bat
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **API anahtarını tanımlayın:**
   `.env.example` dosyasını `.env` adıyla kopyalayın ve kendi Gemini API anahtarınızı ekleyin:
   ```text
   GEMINI_API_KEY=kendi_api_anahtariniz
   ```

4. **Sunucuyu başlatın:**
   ```bash
   uvicorn app:app --reload
   ```
   Tarayıcıda **`http://127.0.0.1:8000`** adresini açarak sohbet arayüzünü, **`http://127.0.0.1:8000/docs`** adresinden ise Swagger API test ekranını kullanabilirsiniz.

## Kendi İşletmenize Uyarlama

- `bilgi_bankasi.txt` içeriğini kendi işletme bilgilerinizle değiştirin (her bilgi bloğu arasında bir boş satır bırakın).
- `rag_motoru.py` içindeki `system_instruction` metninde işletme adını ve yönlendirme telefon numarasını güncelleyin.
- Sunucuyu yeniden başlattığınızda yeni metinler otomatik olarak vektörlenip önbelleğe kaydedilir.

## API Kullanımı

- **İstek:** `POST /sor`
  ```json
  { "soru": "Otopark var mı?" }
  ```
- **Yanıt:** `200 OK`
  ```json
  { "cevap": "Evet, hastalarımız için binanın arkasında ücretsiz açık otopark alanımız mevcuttur." }
  ```