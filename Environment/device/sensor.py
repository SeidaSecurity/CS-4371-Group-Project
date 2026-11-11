#A simulated IOT sensor, will serve as the script for all sensors in lab, dynamically changing from enviorment variables for reuseability.
import os, time, random, json
import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion

#get environment variables from the compose file with fallback to settings for a dummy sensor
BROKER = os.getenv("BROKER", "broker")
DEVICE = os.getenv("DEVICE_ID", "sensor1")
TOPIC = os.getenv("TOPIC", f"icu/{DEVICE}")
INTERVAL = float(os.getenv("INTERVAL", "2"))
LOW = float(os.getenv("LOW", "60"))
HIGH = float(os.getenv("HIGH", "100"))
BASELINE = float(os.getenv("BASELINE", str((LOW + HIGH) / 2)))
STEP = float(os.getenv("STEP", "1"))
PULL = float(os.getenv("PULL", "0.05"))

client = mqtt.Client(CallbackAPIVersion.VERSION2, client_id=DEVICE) #establish sensor as a client under Eclipse Paho MQTT client library

#Attempt to connect to the broker 
while True:
    try:
        client.connect(BROKER, 1883, keepalive=60)
        break
    except OSError:
        print(f"{DEVICE}: broker not up, retrying...", flush=True)
        time.sleep(2)
#handles keep-alive pings
client.loop_start()
value = BASELINE

#Begin publishing readings to the topic
while True:
    value += PULL * (BASELINE - value) + random.gauss(0, STEP)
    value = min(max(value,LOW), HIGH)

    reading = round(value, 1)
    payload = json.dumps({"device": DEVICE, "value": reading, "ts": time.time()})
    client.publish(TOPIC, payload, qos=0)
    print(f"{DEVICE} -> {TOPIC}: {reading}", flush=True)
    time.sleep(INTERVAL * random.uniform(0.7,1.3))
