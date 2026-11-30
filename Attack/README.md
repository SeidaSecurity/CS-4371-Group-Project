# Attack: MQTT Publish Flood

Load generator that reproduces the MQTT publish flood attack described in Hussain et al. (Sensors 2021) against your own lab broker. This tool is used to generate malicious MQTT traffic for PCAP capture and IDS dataset creation.

The attack opens multiple MQTT client connections on separate threads and publishes messages as quickly as possible for a specified duration.

## Run Directly on the Ubuntu Box

Install requirements:

```bash
pip install -r requirements.txt
```

Run the attack:

```bash
python3 flood.py \
  --broker <LAB_BROKER_IP> \
  --duration 30 \
  --flooders 5 \
  --broker-owner
```

## Run as a Container

Build the image:

```bash
docker build -t iot-flood .
```

Run the container:

```bash
docker run --rm iot-flood \
  --broker <LAB_BROKER_IP> \
  --duration 30 \
  --flooders 5 \
  --broker-owner
```

## Useful Options

```text
--broker         Broker hostname or IP address
--topic          Topic to publish to (default: icu/bed1/flood)
--duration       Attack duration in seconds (default: 30)
--flooders       Number of parallel MQTT connections (default: 5)
--size           Payload size multiplier (default: 64)
--client-label   MQTT client ID prefix (default: flooder-)
--broker-owner   Required flag confirming ownership of the target broker
```

## Capturing the Attack Traffic

Run packet capture before starting the flood attack:

```bash
sudo tcpdump -i br-iot -w attack.pcap
```

The Docker bridge used by the project is named `br-iot`.

Capture normal traffic and attack traffic in separate PCAP files so that dataset labeling remains straightforward and reliable.
