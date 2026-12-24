import json

def satir_coz(satir):
    try:
        return json.loads(satir)
    except json.JSONDecodeError:
        return None


if __name__ == "__main__":
    import serial
    import paho.mqtt.client as mqtt

    port = serial.Serial("COM3", 115200, timeout=2)
    istemci = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    istemci.connect("localhost", 1883)
    istemci.loop_start()

    while True:
        satir = port.readline().decode("utf-8", errors="replace").strip()
        if not satir:
            continue
        veri = satir_coz(satir)
        if veri is None:
            print("BOZUK SATIR:", satir)
            continue
        konu = "istasyon/" + veri["cihaz"]
        istemci.publish(konu, satir)
        print(konu, satir)