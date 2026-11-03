#Bed Controller Unit, subscribes to bed sensor topics and sends commands to the pump depending on sensor readings.

import os, time, json
import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion

BROKER = os.getenv("BROKER", "broker")
DEVICE = os.getenv("DEVICE_ID", "control1")
BED = os.getenv("BED", "bed1")
HR_HIGH = float(os.getenv("HR_HIGH", "120"))
SPO2_LOW = float(os.getenv("SPO2_LOW", "29"))

#remember the previous pump state and update when there are changes 
pumpMode = None
alarm_on = False

#paho-mqqt callback methods for when the broker server responds to connections and distributes publish messages
def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe(f"icu/{BED}/heartrate")
    client.subscribe(f"icu/{BED}/spo2")
    client.subscribe(f"icu/{BED}/pump/status")
    print(f"{DEVICE} connected, controlling icu/{BED}/...", flush=True)

def on_message(client, userdata, msg):
    global pumpMode, alarm_on
    data = json.loads(msg.payload)

    #parse revieced publish messages for data of note
    if msg.topic.endswith("/heartrate"):
        wanted = "High" if data["value"] > HR_HIGH else "Normal"
        if wanted != pumpMode:
            pumpMode = wanted
            rate = 5.0 if wanted == "High" else 2.0 #fictional mL/h values
            client.publish(f"icu/{BED}/pump/set", json.dumps({"rate_ml_h": rate, "ts": time.time()}), qos=1)
            print(f"{DEVICE}: HR {data["value"]} -> pump rate {rate} mL/h", flush=True)
    elif msg.topic.endswith("/spo2"):
        low = data["value"] < SPO2_LOW
        if low != alarm_on:
            alarm_on = low
            client.publish(f"icu/{BED}/alarm", json.dumps({"active": low, "reason": "low SpO2", "ts": time.time()}), qos=1)
            print(f"{DEVICE}: SpO2 {data["value"]} -> alarm {'ON' if low else 'OFF'}", flush=True)
    elif msg.topic.endswith("/pump/status"):
        print(f"{DEVICE} pump reports {data}", flush=True)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=DEVICE) # type: ignore
client.on_connect = on_connect
client.on_message = on_message
while True:
    try:
        client.connect(BROKER, 1883, keepalive=60); break
    except OSError:
        print(f"{DEVICE}: broker not ready, retying...", flush=True); time.sleep(2)
client.loop_forever() #reacts to messages, waits idly otherwise.

