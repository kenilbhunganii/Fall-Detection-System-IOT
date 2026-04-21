import paho.mqtt.client as mqtt
from datetime import datetime
import csv
import os

BROKER = "broker.hivemq.com"
PORT = 1883
TOPIC = "fall/status"

CSV_FILE = "data.csv"

# create CSV if not exists
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Time", "Status"])

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected to MQTT Broker!")
        client.subscribe(TOPIC)
    else:
        print("Connection failed")

def on_message(client, userdata, msg):
    message = msg.payload.decode()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"[{now}] Status:", message)

    # Save to CSV
    with open(CSV_FILE, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([now, message])

    # Log fall
    if message == "FALL":
        print("⚠ FALL DETECTED!")

        with open("fall_log.txt", "a") as file:
            file.write(f"{now} - FALL DETECTED\n")

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

print("Connecting to broker...")
client.connect(BROKER, PORT, 60)

client.loop_forever()