import serial 
import json
import paho.mqtt.client as mqtt

port = serial.Serial("COM3", 115200, timeout=2)  # portu aç

istemci = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)   # istemci oluştur
istemci.connect("localhost", 1883)                         # broker'a bağlan (1883 = MQTT'nin standart portu)
istemci.loop_start()                                       # arka planda ağ trafiğini yöneten iş parçacığını başlat
                               # konuya mesaj at
while True:
    ham = port.readline()
    satir = ham.decode("utf-8", errors="replace").strip()
    if satir:
        try:
            veri = json.loads(satir)
        except json.JSONDecodeError:
            print("BOZUK SATIR:", satir)
            continue
        konu = "istasyon/" + veri["cihaz"]   # "istasyon/nucleo-1"
        istemci.publish(konu, satir)
        print(konu, satir) 

        
