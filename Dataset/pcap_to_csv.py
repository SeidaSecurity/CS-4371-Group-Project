from scapy.all import PcapReader, IP, TCP
from scapy.contrib.mqtt import MQTT, MQTTPublish, MQTTConnect
import csv

ATTACKER_IP = "172.18.0.1"
INPUTS = ["normal.pcap", "Attack.pcap"]
OUTPUT = "Dataset/packets.csv"

FIELDS = ["time", "src_ip", "src_port", "dst_ip", "dst_port", "length", "payload_len", "flags", "mqtt_type", "mqtt_qos", "topic", "client_id", "source_file", "label"]

def getMqttFields(pkt):
    fields = {"mqtt_type": "", "mqtt_qos": "", "topic": "", "client_id": ""}
    if MQTT not in pkt:
        return fields
    mqtt = pkt[MQTT]
    fields["mqtt_type"] = mqtt.sprintf("%MQTT.type%")
    fields["mqtt_qos"] = mqtt.QOS
    if MQTTPublish in pkt:
        fields["topic"] = pkt[MQTTPublish].topic.decode(errors="replace")
    if MQTTConnect in pkt:
        fields["client_id"] = pkt[MQTTConnect].clientId.decode(errors="replace")
    return fields

def getLabel(src, dst):
    if src == ATTACKER_IP or dst == ATTACKER_IP:
        return "attack"
    return "normal"

def packetToRow(pkt, sourceFile):
    ip = pkt[IP]
    tcp = pkt[TCP]
    row =  {
        "time": float(pkt.time),
        "src_ip": ip.src,
        "src_port": tcp.sport,
        "dst_ip": ip.dst,
        "dst_port": tcp.dport,
        "length": len(pkt),
        "payload_len": len(tcp.payload),
        "flags": str(tcp.flags),
        "source_file": sourceFile,
        "label": getLabel(ip.src, ip.dst),
    }
    row.update(getMqttFields(pkt))
    return row


def main():
    counts = {"normal": 0, "attack": 0}
    with open(OUTPUT, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for pcap in INPUTS:
            with PcapReader(pcap) as reader:
                for pkt in reader:
                    if IP in pkt and TCP in pkt:
                        row = packetToRow(pkt, pcap)
                        writer.writerow(row)
                        counts[row["label"]] += 1
            print(f"finished {pcap}")
        print("rows written: ", counts)
        
if __name__ == "__main__":
    main()