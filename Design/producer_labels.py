import os
import glob
import csv
import json
from google.cloud import pubsub_v1

# Auto-detect the service account JSON in the current folder
json_files = glob.glob("*.json")
if not json_files:
    raise FileNotFoundError("No service account JSON key found in this folder.")
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.path.abspath(json_files[0])

# TODO: set these
project_id = "sofe4630-ms1-485801"
topic_id = "labelsTopic"  # <-- change if your topic name is different

publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(project_id, topic_id)

csv_path = "Labels.csv"
if not os.path.exists(csv_path):
    raise FileNotFoundError("Labels.csv not found in this folder.")

count = 0
with open(csv_path, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        # row is already a dictionary: {columnName: value, ...}
        message_str = json.dumps(row)           # serialize dict -> JSON string
        message_bytes = message_str.encode("utf-8")

        future = publisher.publish(topic_path, message_bytes)
        future.result()  # wait for ack

        count += 1
        if count % 50 == 0:
            print(f"Published {count} records...")

print(f"Done. Published {count} records to {topic_id}.")
