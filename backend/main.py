import sqlite3
import json
from contextlib import asynccontextmanager
from pathlib import Path

import paho.mqtt.client as mqtt
from fastapi import FastAPI
from fastapi.responses import FileResponse

VT_DOSYA = "olcumler.db"


def baglan():
    return sqlite3.connect(VT_DOSYA)


def tablo_olustur():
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


def olcum_kaydet(satir):
    """JSON satırı tabloya yazar. Başarılıysa True, bozuksa False."""
    try:
        veri = json.loads(satir)
    except json.JSONDecodeError:
        print("BOZUK MESAJ:", satir)
        return False

    ivme = veri.get("ivme", {})
    with baglan() as vt:
        vt.execute(
            "INSERT INTO olcum (cihaz, sicaklik, ivme_x, ivme_y, ivme_z, hata) VALUES (?, ?, ?, ?, ?, ?)",
            (veri.get("cihaz"), veri.get("sicaklik"),
             ivme.get("x"), ivme.get("y"), ivme.get("z"),
             veri.get("hata")),
        )
    return True


# ---- MQTT ----
def mesaj_geldi(istemci, userdata, mesaj):
    olcum_kaydet(mesaj.payload.decode())


def baglandi(istemci, userdata, flags, reason_code, properties):
    print("MQTT BAGLANDI:", reason_code)
    istemci.subscribe("istasyon/#")


@asynccontextmanager
async def yasam_dongusu(app):
    # sunucu açılırken
    tablo_olustur()
    dinleyici = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    dinleyici.on_connect = baglandi
    dinleyici.on_message = mesaj_geldi
    dinleyici.connect("localhost", 1883)
    dinleyici.loop_start()
    yield
    # sunucu kapanırken
    dinleyici.loop_stop()
    dinleyici.disconnect()


app = FastAPI(lifespan=yasam_dongusu)


# ---- HTTP uçları ----
def satiri_sozluge(s):
    return {"id": s[0], "cihaz": s[1], "sicaklik": s[2],
            "ivme": {"x": s[3], "y": s[4], "z": s[5]},
            "hata": s[6], "zaman": s[7]}


SECIM = "SELECT id, cihaz, sicaklik, ivme_x, ivme_y, ivme_z, hata, zaman FROM olcum "


@app.get("/")
def ana_sayfa():
    return {"mesaj": "Merhaba, ben Serra'nin backend'i"}


@app.get("/olcumler")
def olcumleri_getir(limit: int = 10):
    with baglan() as vt:
        satirlar = vt.execute(SECIM + "ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [satiri_sozluge(s) for s in satirlar]


@app.get("/olcumler/son")
def olcumler_grafik(dakika: int = 10):
    with baglan() as vt:
        satirlar = vt.execute(
            SECIM + "WHERE zaman >= datetime('now', ?) ORDER BY id ASC",
            (f"-{dakika} minutes",),
        ).fetchall()
    return [satiri_sozluge(s) for s in satirlar]


@app.get("/panel")
def panel():
    return FileResponse(Path(__file__).parent.parent / "web" / "index.html")