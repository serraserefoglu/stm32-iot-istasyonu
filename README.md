# STM32 IoT İstasyonu

NUCLEO-F767ZI kartı dahili sıcaklık sensörünü ve MPU6050 ivmeölçeri okur, veriyi JSON olarak UART'tan gönderir. Bir Python köprüsü bu veriyi MQTT'ye aktarır; FastAPI backend'i SQLite'a kaydeder ve bir web panelinde canlı gösterir.

## Mimari

```
NUCLEO-F767ZI ──UART/USB──▶ Köprü (Python, Windows) ──MQTT──▶ Mosquitto (WSL)
  ADC1 dahili sıcaklık                                              │
  MPU6050 (I2C1)                                                    ▼
                                         Web paneli ◀──HTTP── Backend (FastAPI + SQLite, WSL)
```

| Klasör | İçerik |
|---|---|
| `firmware/IOT_ISTASYON` | STM32CubeIDE projesi (HAL, C) |
| `bridge/` | UART → MQTT köprüsü ve testleri |
| `backend/` | MQTT dinleyici, SQLite, REST uçları ve testleri |
| `web/` | Canlı panel (Chart.js) |
| `ci/` | Jenkins Docker imajı |

## Gereksinimler ve doğrulama

| No | Gereksinim | Nasıl doğrulandı |
|---|---|---|
| GER-1 | Kart her 1 s'de bir JSON satırı gönderir | Seri terminalde gözlem |
| GER-2 | IMU okunamazsa satırda `"hata":"mpu6050"` alanı olur, sıcaklık gönderilmeye devam eder | Çalışırken SDA hattı sökülerek |
| GER-3 | Köprü bozuk satırı loglar ve atlar | Reset sonrası gelen JSON olmayan satır + birim testleri |
| GER-4 | Kayıtlar UTC zaman damgası taşır | SQLite `CURRENT_TIMESTAMP` |
| GER-5 | Panel son 10 dakikanın sıcaklık grafiğini gösterir | Tarayıcıda gözlem |
| GER-6 | 10 s veri gelmezse panel "çevrimdışı" gösterir | Köprü durdurularak |

Kapsam dışı (ilk sürüm): Ethernet, FreeRTOS, kimlik doğrulama/TLS.

## Veri biçimi

```json
{"cihaz":"nucleo-1","sicaklik":29.8,"ivme":{"x":21,"y":-12,"z":1036}}
{"cihaz":"nucleo-1","sicaklik":29.8,"hata":"mpu6050"}
```

- `sicaklik`: °C, 0,1 çözünürlükle (firmware'de tam sayı onda bir derece olarak hesaplanır)
- `ivme`: mili-g (±2g aralığı, 1 g = 16384 ham değer)
- MQTT konusu: `istasyon/<cihaz>`

## Çalıştırma

**1. Firmware:** `firmware/IOT_ISTASYON` projesini STM32CubeIDE'de açıp karta yükleyin.
MPU6050 bağlantısı: VCC → 3V3, GND → GND, SCL → PB8 (D15), SDA → PB9 (D14).

**2. Broker (WSL):**
```bash
sudo apt install mosquitto mosquitto-clients
```

**3. Backend (WSL):**
```bash
sudo apt install python3-fastapi python3-paho-mqtt uvicorn
cd backend
uvicorn main:app --port 8000
```

**4. Köprü (Windows, COM portu WSL'den görülmediği için):**
```powershell
cd bridge
python -m pip install -r requirements.txt
python kopru.py
```

**5. Panel:** http://127.0.0.1:8000/panel

## Testler

Donanım gerektirmeyen 8 birim testi:
```bash
python3 -m pytest -v
```
- `bridge/test_kopru.py`: geçerli/geçersiz satır sınıfları (denklik paylarına ayırma)
- `backend/test_main.py`: kayıt mantığı; her test `tmp_path` üzerinde geçici bir veritabanı kullanır

Mantık donanımdan ayrıldı: köprüde `satir_coz()`, backend'de `olcum_kaydet()` saf fonksiyonlardır. Seri port ve MQTT bağlantısı yalnızca program çalıştırıldığında açılır.

## CI

Jenkins (Docker) repodaki `Jenkinsfile` ile testleri çalıştırır. Jenkins imajı: `ci/Dockerfile.jenkins`.
İlk build, temiz ortamda `paho-mqtt` eksik olduğu için kırmızı çıktı; imaja bağımlılıklar eklenerek düzeltildi.

## Bilinen sınırlar

- **Sıcaklık çözünürlüğü:** mV tam sayı olarak hesaplandığı için değerler yaklaşık 0,4 °C'lik basamaklarla değişir. Kartta birkaç ölçümün ortalaması alınarak iyileştirilebilir.
- **IMU yeniden bağlantısı:** Sensörün beslemesi kesilip geri gelirse uyku modunda açılır; okuma başarılı görünür ama ivme 0 döner. Hata sonrası yeniden uyandırma eklenmedi.
- **Klon sensör:** WHO_AM_I `0x72` döndürür (orijinal `0x68`); register haritası aynıdır.
- **Kalibrasyon yok:** İvme değerlerinde sensöre özgü ofset bulunur.