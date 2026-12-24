# stm32-iot-istasyonu

NUCLEO-F767ZI kartından sıcaklık ve ivme verisini toplayıp MQTT üzerinden bir sunucuya taşıyan, kaydeden ve web sayfasında canlı gösteren uçtan uca bir IoT sistemi.

## Mimari

NUCLEO-F767ZI (dahili sıcaklık + MPU6050) → UART → Python köprüsü → MQTT (Mosquitto) → FastAPI + SQLite → Web sayfası

## Gereksinimler

- GER-1: Kart her 1 saniyede bir sıcaklık ve ivme ölçüp UART'tan tek satırlık JSON olarak gönderir.
- GER-2: MPU6050 okunamazsa kart ivme yerine `"hata": "mpu6050"` alanı gönderir, sıcaklığı göndermeye devam eder.
- GER-3: Köprü, JSON olarak çözülemeyen bir satır gelirse o satırı log'a yazıp atlar, çalışmaya devam eder.
- GER-4: Backend her ölçümü UTC zaman damgasıyla veritabanına kaydeder.
- GER-5: Web sayfası son ölçümü ve son 10 dakikanın grafiğini gösterir.
- GER-6: Cihazdan 10 saniye boyunca veri gelmezse sayfa "Cihaz çevrimdışı" uyarısı gösterir.

## İlk sürümde olmayanlar

- Ethernet ve FreeRTOS (kart, verileri ST-LINK'in sanal seri portundan gönderiyor)
- Kullanıcı girişi ve TLS şifreleme

## Klasörler

- `firmware/` STM32CubeIDE projesi
- `bridge/` UART → MQTT köprüsü
- `backend/` FastAPI + SQLite
- `web/` Arayüz
- `docs/` Şemalar ve notlar