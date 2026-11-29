import csv
import subprocess

TSHARK = r"C:\Program Files\Wireshark\tshark.exe"
ATTACKER_IP = "172.18.0.1"
INPUTS = ["normal.pcap", "normalCature.pcap", "Attack.pcap"]

# Output files, split by label like the paper's ICUDatasetProcessed (normal vs Attack)
OUTPUTS = {0: "Dataset/normal.csv", 1: "Dataset/attack.csv"}
CLASS_NAMES = {0: "patientMonitoring", 1: "Attack"}

# The fields used in the paper's pcap2Csv.py (tshark names, extraction order)
FIELDS = [
    # frame
    "frame.time_delta", "frame.time_relative", "frame.len",
    # flow
    "ip.src", "ip.dst", "tcp.srcport", "tcp.dstport", "ip.proto", "ip.ttl",
    # tcp
    "tcp.flags", "tcp.time_delta", "tcp.len", "tcp.ack", "tcp.connection.fin",
    "tcp.connection.rst", "tcp.connection.synack", "tcp.connection.syn",
    "tcp.flags.ack", "tcp.flags.fin", "tcp.flags.push", "tcp.flags.reset",
    "tcp.flags.syn", "tcp.flags.urg", "tcp.hdr_len", "tcp.payload",
    "tcp.pdu.size", "tcp.window_size_value", "tcp.checksum",
    # mqtt
    "mqtt.clientid", "mqtt.clientid_len", "mqtt.conack.flags", "mqtt.conack.val",
    "mqtt.conflag.passwd", "mqtt.conflag.qos", "mqtt.conflag.reserved",
    "mqtt.conflag.retain", "mqtt.conflag.willflag", "mqtt.conflags",
    "mqtt.dupflag", "mqtt.hdrflags", "mqtt.kalive", "mqtt.len", "mqtt.msg",
    "mqtt.msgtype", "mqtt.qos", "mqtt.retain", "mqtt.topic", "mqtt.topic_len",
    "mqtt.ver", "mqtt.willmsg_len",
]

# Newer Wireshark renamed tcp.connection.sack -> tcp.connection.synack.
# Use the paper's name in the output so columns match their dataset.
RENAME = {"tcp.connection.synack": "tcp.connection.sack"}

# Exact column order of the paper's dataset CSVs (ICUDatasetProcessed/*.csv)
OUT_COLUMNS = [
    "frame.time_delta", "frame.time_relative", "frame.len",
    "ip.src", "ip.dst", "tcp.srcport", "tcp.dstport",
    "tcp.flags", "tcp.time_delta", "tcp.len", "tcp.ack", "tcp.connection.fin",
    "tcp.connection.rst", "tcp.connection.sack", "tcp.connection.syn",
    "tcp.flags.ack", "tcp.flags.fin", "tcp.flags.push", "tcp.flags.reset",
    "tcp.flags.syn", "tcp.flags.urg", "tcp.hdr_len", "tcp.payload",
    "tcp.pdu.size", "tcp.window_size_value", "tcp.checksum",
    "mqtt.clientid", "mqtt.clientid_len", "mqtt.conack.flags", "mqtt.conack.val",
    "mqtt.conflag.passwd", "mqtt.conflag.qos", "mqtt.conflag.reserved",
    "mqtt.conflag.retain", "mqtt.conflag.willflag", "mqtt.conflags",
    "mqtt.dupflag", "mqtt.hdrflags", "mqtt.kalive", "mqtt.len", "mqtt.msg",
    "mqtt.msgtype", "mqtt.qos", "mqtt.retain", "mqtt.topic", "mqtt.topic_len",
    "mqtt.ver", "mqtt.willmsg_len",
    "ip.proto", "ip.ttl",
    "class", "label",
]


def runTshark(pcap, outPath):
    # Same command and -E settings as the paper's pcap2Csv.py
    cmd = [TSHARK, "-r", pcap, "-T", "fields"]
    for field in FIELDS:
        cmd += ["-e", field]
    cmd += ["-E", "header=y", "-E", "separator=,", "-E", "quote=d", "-E", "occurrence=f"]
    with open(outPath, "wb") as out:
        subprocess.run(cmd, stdout=out, check=True)


def getLabel(row):
    if ATTACKER_IP in (row["ip.src"], row["ip.dst"]):
        return 1
    return 0


def main():
    csv.field_size_limit(10**8)
    counts = {0: 0, 1: 0}
    files = {label: open(path, "w", newline="") for label, path in OUTPUTS.items()}
    writers = {}
    for label, f in files.items():
        # QUOTE_ALL mirrors tshark's quote=d so long payloads can't shift columns
        writers[label] = csv.DictWriter(f, fieldnames=OUT_COLUMNS, quoting=csv.QUOTE_ALL)
        writers[label].writeheader()

    try:
        for pcap in INPUTS:
            rawPath = "Dataset/" + pcap + "_raw.csv"
            runTshark(pcap, rawPath)
            with open(rawPath, newline="") as f:
                for row in csv.DictReader(f):
                    for old, new in RENAME.items():
                        row[new] = row.pop(old)
                    label = getLabel(row)
                    row["label"] = label
                    row["class"] = CLASS_NAMES[label]
                    writers[label].writerow(row)
                    counts[label] += 1
            print(f"finished {pcap}")
    finally:
        for f in files.values():
            f.close()

    print("rows written (0=normal, 1=attack):", counts)
    for label, path in OUTPUTS.items():
        print(f"  {path}: {counts[label]} rows")


if __name__ == "__main__":
    main()
