#Simulated infusion pump that subscribes to its command topic and publishes status after commands and periodically.

import os, time, json
import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion


BROKER = os.getenv("BROKER", "broker")
DEVICE = os.getenv("DEVICE_ID", "pump1")
BED = os.getenv("BED", "bed1")
STATUS_EVERY = float(os.getenv("STATUS_EVERY", "10"))

rate = 2.0 #current infusion rate, mL/h

def report(client):
    client.publish(f"icu/{BED}/pump/status", json.dumps({"device": DEVICE, "rate mL/h": rate, "ts": time.time()}), qos=1)

#Define what pump should do on callback methods
def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe(f"icu/{BED}/pump/set")
    print(f"{DEVICE} connected. Awaiting commands", flush=True)

def on_message(client, userdata, msg):
    global rate
    rate =json.loads(msg.payload)["rate_ml_h"]
    print(f"{DEVICE}: rate set to {rate} mL/h", flush=True)
    report(client)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,client_id=DEVICE) # type: ignore
client.on_connect = on_connect
client.on_message = on_message

while True:
    try:
        client.connect(BROKER, 1883, keepalive=60); break
    except OSError:
        print(f"{DEVICE}: broker not ready, retrying...", flush=True); time.sleep(2)
client.loop_start()
while True:
    time.sleep(STATUS_EVERY)
    report(client)