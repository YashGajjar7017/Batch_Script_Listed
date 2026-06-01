import csv
import json

# Read CSV file
csv_file = 'iot_data.csv'
json_file = 'iot_data.json'

data = []
with open(csv_file, 'r', encoding='utf-8') as f:
    csv_reader = csv.DictReader(f)
    for row in csv_reader:
        # Skip empty rows
        if any(row.values()):
            data.append(row)

# Write to JSON file
with open(json_file, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"Successfully converted {csv_file} to {json_file}")
