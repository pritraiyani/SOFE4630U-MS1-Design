import os
import glob
import json
from google.cloud import pubsub_v1

# Auto-detect the service account JSON in the current folder
json_files = glob.glob("*.json")
if not json_files:
    raise FileNotFoundError("No service account JSON key found in this folder.")
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.path.abspath(json_files[0])

# TODO: set these
project_id = "sofe4630-ms1-485801"
subscription_id = "labelsTopic-sub"  # <-- change if your subscription name is different

subscriber = pubsub_v1.SubscriberClient()
subscription_path = subscriber.subscription_path(project_id, subscription_id)

def callback(message: pubsub_v1.subscriber.message.Message) -> None:
    try:
        data_str = message.data.decode("utf-8")
        record = json.loads(data_str)  # deserialize JSON -> dict

        print("---- Record ----")
        for k, v in record.items():
            print(f"{k}: {v}")

        message.ack()
    except Exception as e:
        print("Error processing message:", e)
        # Optionally: message.nack()  # re-deliver later

print(f"Listening on {subscription_id}...")
streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)

try:
    streaming_pull_future.result()
except KeyboardInterrupt:
    streaming_pull_future.cancel()
    print("Stopped.")
