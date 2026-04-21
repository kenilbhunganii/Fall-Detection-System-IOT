import paho.mqtt.client as mqtt
import requests
from datetime import datetime
import time

# ======================================
# TELEGRAM SETTINGS
# ======================================

BOT_TOKEN = "8231463436:AAFUY3r5aPYvyvafWmSbL4iK1w81gF0lS6Q"
CHAT_ID = "1705767270"

def send_telegram_alert(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }

    try:
        requests.post(url, data=payload)
        print("Telegram alert sent!")
    except Exception as e:
        print("Telegram error:", e)

# ======================================
# MQTT SETTINGS
# ======================================

MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = "fall/status"

last_status = "OK"

# ======================================
# COOLDOWN SETTINGS
# ======================================

last_alert_time = 0
ALERT_COOLDOWN = 10  # seconds

# ======================================
# MQTT CALLBACKS
# ======================================

def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT")
    client.subscribe(MQTT_TOPIC)

def on_message(client, userdata, msg):

    global last_status
    global last_alert_time

    status = msg.payload.decode()
    print("Status:", status)

    if status == "FALL":

        current_time = time.time()

        if current_time - last_alert_time > ALERT_COOLDOWN:

            time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            alert_message = (
                "🚨 FALL DETECTED!\n"
                f"Time: {time_now}\n"
                "Immediate attention required."
            )

            send_telegram_alert(alert_message)

            last_alert_time = current_time

    last_status = status

# ======================================
# START MQTT CLIENT
# ======================================

client = mqtt.Client()

client.on_connect = on_connect
client.on_message = on_message

print("Connecting to MQTT...")

client.connect(MQTT_BROKER, MQTT_PORT, 60)

client.loop_forever()