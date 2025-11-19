import json
import csv

JSON_FILE = r"webapp\results.json"
CSV_FILE = "label_full.csv"

# Load dictionary JSON
with open(JSON_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

# Sort by numeric part of id (e.g., testa_0001 → 1)
def id_key(k):
    # extract digits at the end
    return int(''.join(filter(str.isdigit, k)))

sorted_items = sorted(data.items(), key=lambda x: id_key(x[0]))

# Write CSV
with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id", "answer"])  # header

    for key, value in sorted_items:
        writer.writerow([key, value])

print("Done! Sorted CSV saved to", CSV_FILE)