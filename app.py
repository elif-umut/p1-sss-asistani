from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from rag_motoru import soru_cevapla

klasor = Path(__file__).resolve().parent
INDEX_DOSYASI = klasor / "static" / "index.html"

app = FastAPI(title="Akıllı SSS Asistanı")


class SoruIstegi(BaseModel):
    soru: str


@app.get("/")
def ana_sayfa():
    """Tarayıcıda sohbet arayüzünü (static/index.html) açar."""
    return FileResponse(INDEX_DOSYASI)


@app.post("/sor")
def sor(istek: SoruIstegi):
    """Gelen JSON sorusunu RAG motoruna iletir ve yanıtı JSON olarak döndürür."""
    temiz_soru = istek.soru.strip()
    if not temiz_soru:
        raise HTTPException(status_code=400, detail="Lütfen bir soru yazın.")

    try:
        yanit = soru_cevapla(temiz_soru)
        return {"cevap": yanit}
    except Exception as hata:
        print(f"API Hatası: {hata}")
        raise HTTPException(status_code=500, detail="Yanıt üretilirken bir sorun oluştu.")