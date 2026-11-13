# Attack: MQTT publish flood

Load generator that reproduces the "MQTT publish flood" attack from Hussain et
al. (Sensors 2021) against YOUR OWN lab broker, so you can capture a window of
attack traffic for the IDS dataset. Point it only at your isolated lab broker.

## Run directly on the Ubuntu box (invader machine)
    pip install -r requirements.txt
    python3 flood.py --broker <LAB_BROKER_IP> --duration 30 --workers 5 --i-own-this-broker

## Run as a container
    docker build -t iot-flood .
    docker run --rm iot-flood --broker <LAB_BROKER_IP> --duration 30 --workers 5 --i-own-this-broker

## Useful options
    --rate 50        throttle to 50 msg/s per worker (0 = as fast as possible)
    --qos 1          use QoS 1 (adds PUBACKs; heavier on the broker)
    --size 256       payload bytes
    --topic ...      topic to publish to

## Capturing the window (run on the host before you start the flood)
    sudo tcpdump -i br-iot -w attack.pcap     # Linux host, Docker bridge named br-iot
Capture normal and attack traffic in SEPARATE files so labeling is trivial.
