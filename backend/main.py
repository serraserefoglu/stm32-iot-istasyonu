import sqlite3
import json
import paho.mqtt.client as mqtt
from fastapi import FastAPI
from pathlib import Path
from fastapi.responses import FileResponse

app = FastAPI()
VT_DOSYA = "olcumler.db"


def baglan():
    return sqlite3.connect(VT_DOSYA)


# Sunucu açılırken tablo yoksa oluştur
with baglan() as vt:
    vt.execute("""
        CREATE TABLE IF NOT EXISTS olcum (
            id       INTEGER PRIMARY KEY,
            cihaz    TEXT,
            sicaklik REAL,
            ivme_x   INTEGER,
            ivme_y   INTEGER,
            ivme_z   INTEGER,
            hata     TEXT,
            zaman    TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)


# MQTT'den mesaj gelince paho bu fonksiyonu kendisi çağırır
def mesaj_geldi(istemci, userdata, mesaj):
    satir = mesaj.payload.decode()
    try:
        veri = json.loads(satir)
    except json.JSONDecodeError:
        print("BOZUK MESAJ:", satir)
        return

    ivme = veri.get("ivme", {})   # hatalı satırda ivme yok → boş sözlük

    with baglan() as vt:
        vt.execute(
            "INSERT INTO olcum (cihaz, sicaklik, ivme_x, ivme_y, ivme_z, hata) VALUES (?, ?, ?, ?, ?, ?)",
            (veri.get("cihaz"), veri.get("sicaklik"),
             ivme.get("x"), ivme.get("y"), ivme.get("z"),
             veri.get("hata")),
        )


# MQTT dinleyicisi: sunucu açılınca bir kez kurulur, arka planda çalışır
def baglandi(istemci, userdata, flags, reason_code, properties):
    print("MQTT BAGLANDI:", reason_code)
    istemci.subscribe("istasyon/#")       # abonelik bağlantı onaylanınca


dinleyici = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
dinleyici.on_connect = baglandi
dinleyici.on_message = mesaj_geldi
dinleyici.connect("localhost", 1883)
dinleyici.loop_start()


@app.get("/")
def ana_sayfa():
    return {"mesaj": "Merhaba, ben Serra'nin backend'i"}


@app.get("/olcumler")
def olcumleri_getir(limit: int = 10):
    with baglan() as vt:
        satirlar = vt.execute(
            "SELECT id, cihaz, sicaklik, ivme_x, ivme_y, ivme_z, hata, zaman "
            "FROM olcum ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        {"id": s[0], "cihaz": s[1], "sicaklik": s[2],
         "ivme": {"x": s[3], "y": s[4], "z": s[5]},
         "hata": s[6], "zaman": s[7]}
        for s in satirlar
    ]

@app.get("/olcumler/son")
def olcumler_grafik(dakika: int = 10):
    with baglan() as vt:
        satirlar = vt.execute(
            "SELECT id, cihaz, sicaklik, ivme_x, ivme_y, ivme_z, hata, zaman "
            "FROM olcum WHERE zaman >= datetime('now', ?) ORDER BY id ASC",   # ← 1 ve 2
            (f"-{dakika} minutes",),                                           # ← 3
        ).fetchall()
    return [
        {"id": s[0], "cihaz": s[1], "sicaklik": s[2],
         "ivme": {"x": s[3], "y": s[4], "z": s[5]},
         "hata": s[6], "zaman": s[7]}
        for s in satirlar
    ]

@app.get("/panel")
def panel():
    return FileResponse(Path(__file__).parent.parent / "web" / "index.html")
