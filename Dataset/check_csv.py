import csv
from collections import Counter

CSV_FILE = "Dataset/packets.csv"
ATTACKER_IP = "172.18.0.1"

labels = Counter()
by_file = Counter()
topics = Counter()
problems = 0

with open(CSV_FILE, newline="") as f:
    for row in csv.DictReader(f):
        labels[row["label"]] += 1
        by_file[(row["source_file"], row["label"])] += 1
        if row["topic"]:
            topics[(row["topic"], row["label"])] += 1

        involves_attacker = ATTACKER_IP in (row["src_ip"], row["dst_ip"])
        if involves_attacker != (row["label"] == "attack"):
            problems += 1
        if row["source_file"] == "normal.pcap" and row["label"] != "normal":
            problems += 1

print("labels:", dict(labels))
print("\nrows per file/label:")
for key, n in by_file.items():
    print(" ", key, n)
print("\ntopics:")
for (topic, label), n in topics.most_common(10):
      print(" ", topic[:40], label, n)