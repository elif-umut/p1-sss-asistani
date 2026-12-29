import os
import math
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

klasor = Path(__file__).resolve().parent
load_dotenv(dotenv_path=klasor / ".env")

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
# Bilgi parçalarını metin -> vektör biçiminde tutar.
vektor_haritasi = {}  # Bilgi metinlerini embedding vektörleriyle eşler.

# Bilgi bankası dosyasını yükler ve her satırı ayrı bilgi parçası olarak vektörler.
bilgi_dosyasi = os.path.join(os.path.dirname(__file__), "bilgi_bankasi.txt")  # Bilgi dosyasının bu kodla aynı klasördeki yolunu oluşturur.
if os.path.exists(bilgi_dosyasi):  # Dosya mevcutsa içeriğini işler.
    with open(bilgi_dosyasi, "r", encoding="utf-8") as dosya:  # Bilgi dosyasını UTF-8 olarak açar ve dosya kapanmasını sağlar.
        for satir in dosya:  # Dosyadaki her satırı tek tek okur.
            metin = satir.strip()  # Satırın başındaki ve sonundaki boşlukları temizler.
            if metin:  # Boş satırları embedding işlemine dahil etmez.
                sonuc = client.models.embed_content(  # Metni Gemini embedding modeline gönderir.
                    model="gemini-embedding-001",  # Kullanılacak gömme (vektörleme) modelini belirtir.
                    contents=metin  # Vektöre dönüştürülecek bilgi metnini verir.
                )
                vektor_haritasi[metin] = sonuc.embeddings[0].values  # Oluşan vektörü, metnin karşılığı olarak kaydeder.


def kosinus_benzerligi(a, b) -> float:  # İki vektörün yön benzerliğini hesaplayan fonksiyon.
    """İki vektör arasındaki benzerlik puanını 0 ile 1 arasında hesaplar."""  # Fonksiyonun açıklamasını dökümantasyon olarak verir.
    pay = sum(x * y for x, y in zip(a, b))  # Aynı konumdaki bileşenlerin çarpımlarını toplayarak iç çarpımı hesaplar.
    buyukluk_a = math.sqrt(sum(x * x for x in a))  # Birinci vektörün uzunluğunu hesaplar.
    buyukluk_b = math.sqrt(sum(y * y for y in b))  # İkinci vektörün uzunluğunu hesaplar.
    if not buyukluk_a or not buyukluk_b:  # Herhangi bir vektörün sıfır olup olmadığını kontrol eder.
        return 0.0  # Sıfır büyüklüklü vektör için benzerliği sıfır döndürür.
    return pay / (buyukluk_a * buyukluk_b)  # İç çarpımı vektör büyüklüklerinin çarpımına bölerek kosinüs benzerliğini verir.


def soru_cevapla(soru: str) -> str:  # Müşteri sorusuna bilgi bankasına göre yanıt veren fonksiyon.
    """Verilen müşteri sorusuna yalnızca bilgi bankasındaki en ilgili 2 parçaya göre yanıt döndürür."""  # Fonksiyonun davranışını açıklar.
    temiz_soru = soru.strip()  # Kullanıcının sorusundaki gereksiz boşlukları temizler.
    if not temiz_soru:  # Soru boşsa devam etmez.
        return "Lütfen bir soru yazın."  # Boş soru kullanıcıya anlaşılır biçimde bildirilir.

    if not vektor_haritasi:  # Bilgi bankası yüklenmemiş veya boşsa kontrol eder.
        return "Bilgi bankası şu an boş. Lütfen bilgi_bankasi.txt dosyasını kontrol edin."  # Bilgi dosyasıyla ilgili kullanıcıya yol gösterir.

    # 1. Soruyu aynı embedding modeliyle vektöre çevirir.
    soru_sonucu = client.models.embed_content(  # Kullanıcının sorusunu vektöre dönüştürür.
        model="gemini-embedding-001",  # Bilgi parçalarıyla aynı embedding modelini kullanır.
        contents=temiz_soru  # Temizlenmiş müşteri sorusunu modele gönderir.
    )
    soru_vektoru = soru_sonucu.embeddings[0].values  # Soru için oluşturulan ilk embedding vektörünü alır.

    # Bilgi parçalarının her biriyle kosinüs benzerliği hesaplanır.
    sonuclar = []  # Puanlı sonuçları saklamak için boş liste oluşturur.
    for metin, vektor in vektor_haritasi.items():  # Her bilgi metni ve vektörünü gezerek benzerlik hesaplar.
        skor = kosinus_benzerligi(soru_vektoru, vektor)  # Soru ile bilgi parçası arasındaki benzerlik puanını hesaplar.
        sonuclar.append((skor, metin))  # Skor ve ilgili metni sonuç listesine ekler.

    # 2. En yüksek skorlu 2 parçayı sıralayıp bağlam metnini oluşturur.
    sonuclar.sort(key=lambda sonuc: sonuc[0], reverse=True)  # Sonuçları en yüksek benzerlik puanı önce gelecek şekilde sıralar.
    baglam = "\n".join(metin for _, metin in sonuclar[:2])  # En yüksek puanlı iki metni model bağlamı olarak birleştirir.

    # 3. Modelden yalnızca bağlamdaki bilgilere dayalı müşteri dostu yanıt alır.
    cevap = client.models.generate_content(  # Gemini metin üretim modelini çağırır.
        model="gemini-3.5-flash-lite",  # Hızlı ve etkili yanıt üretmek için seçilen modeli belirtir.
        contents=f"Bilgiler:\n{baglam}\n\nMüşteri Sorusu: {temiz_soru}",  # Bilgi bağlamını ve müşteri sorusunu modele gönderir.
        config=types.GenerateContentConfig(  # Yanıt üretimi için model yapılandırmasını oluşturur.
            system_instruction=(  # Modelin yanıt kurallarını belirleyen sistem talimatı.
                "Yalnızca verilen Bilgiler bölümünü kullanarak Türkçe, müşteri dostu ve "  # Yalnızca bağlamı kullanmasını ve Türkçe yanıt vermesini ister.
                "net yanıt ver. Bilgilerde bulunmayan bir bilgiyi uydurma."  # Bilgileri uydurmamasını ve yanıtı net tutmasını ister.
            ),
            temperature=0.2  # Daha kararlı ve daha az yaratıcı yanıtlar üretir.
        )
    )
    return cevap.text  # Modelin ürettiği metin yanıt olarak döndürülür.


if __name__ == "__main__":  # Dosya doğrudan çalıştırıldığında aşağıdaki bloğu çalıştırır.
    deneme_sorusu = input("Test sorusu: ")  # Terminalden kullanıcıdan test sorusu ister.
    print("Asistan:", soru_cevapla(deneme_sorusu))  # Kullanıcının sorusu için üretilen yanıtı ekrana yazdırır.