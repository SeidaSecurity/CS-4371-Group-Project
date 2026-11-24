import csv
import subprocess

TSHARK = r"C:\Program Files\Wireshark\tshark.exe"
ATTACKER_IP = "172.18.0.1"
INPUTS = ["normal.pcap", "Attack.pcap"]
OUTPUT = "Dataset/dataset.csv"


# The fields that were used in the paper.
FIELDS = [  # frame
    "frame.time_delta",
    "frame.time_relative",
    "frame.len",
    # flow
    "ip.src",
    "ip.dst",
    "tcp.srcport",
    "tcp.dstport",
    "ip.proto",
    "ip.ttl",
    # tcp
    "tcp.flags",
    "tcp.time_delta",
    "tcp.len",
    "tcp.ack",
    "tcp.connection.fin",
    "tcp.connection.rst",
    "tcp.connection.synack",
    "tcp.connection.syn",
    "tcp.flags.ack",
    "tcp.flags.fin",
    "tcp.flags.push",
    "tcp.flags.reset",
    "tcp.flags.syn",
    "tcp.flags.urg",
    "tcp.hdr_len",
    "tcp.payload",
    "tcp.pdu.size",
    "tcp.window_size_value",
    "tcp.checksum",
    # mqtt
    "mqtt.clientid",
    "mqtt.clientid_len",
    "mqtt.conack.flags",
    "mqtt.conack.val",
    "mqtt.conflag.passwd",
    "mqtt.conflag.qos",
    "mqtt.conflag.reserved",
    "mqtt.conflag.retain",
    "mqtt.conflag.willflag",
    "mqtt.conflags",
    "mqtt.dupflag",
    "mqtt.hdrflags",
    "mqtt.kalive",
    "mqtt.len",
    "mqtt.msg",
    "mqtt.msgtype",
    "mqtt.qos",
    "mqtt.retain",
    "mqtt.topic",
    "mqtt.topic_len",
    "mqtt.ver",
    "mqtt.willmsg_len",
]


def runTshark(pcap, outPath):
    cmd = [TSHARK, "-r", pcap, "-T", "fields"]
    for field in FIELDS:
        cmd += ["-e", field]
    cmd += [
        "-E",
        "header=y",
        "-E",
        "separator=,",
        "-E",
        "quote=d",
        "-E",
        "occurrence=f",
    ]
    with open(outPath, "wb") as out:
        subprocess.run(cmd, stdout=out, check=True)


def getLabel(row):
    if ATTACKER_IP in (row["ip.src"], row["ip.dst"]):
        return 1
    return 0


def main():
    csv.field_size_limit(10**8)
    counts = {0: 0, 1: 0}
    with open(OUTPUT, "w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=FIELDS + ["label"])
        writer.writeheader()
        for pcap in INPUTS:
            rawPath = "Dataset/" + pcap + "_raw.csv"
            runTshark(pcap, rawPath)
            with open(rawPath, newline="") as f:
                for row in csv.DictReader(f):
                    row["label"] = getLabel(row)
                    writer.writerow(row)
                    counts[row["label"]] += 1
            print(f"finished {pcap}")
    print("rows written (0=normal, 1=attack):", counts)


if __name__ == "__main__":
    main()
