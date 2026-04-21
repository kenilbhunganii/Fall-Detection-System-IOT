import paho.mqtt.client as mqtt
import requests
from flask import Flask, render_template, jsonify
from datetime import datetime
import threading
import time

# ==============================
# TELEGRAM SETTINGS
# ==============================

BOT_TOKEN = "8231463436:AAFUY3r5aPYvyvafWmSbL4iK1w81gF0lS6Q"
CHAT_ID = "1705767270"

def send_telegram_alert(message):

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }

    try:
        r = requests.post(url, data=payload)
        print("Telegram response:", r.status_code)
    except Exception as e:
        print("Telegram error:", e)

# ==============================
# MQTT SETTINGS
# ==============================

MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = "fall/status"

# ==============================
# GLOBAL VARIABLES
# ==============================

status = "OK"
fall_count = 0
last_event_time = "None"

last_alert_time = 0
ALERT_COOLDOWN = 10

history = []

# ==============================
# MQTT CALLBACKS
# ==============================

def on_connect(client, userdata, flags, rc):

    print("Connected to MQTT with code:", rc)

    if rc == 0:
        print("Subscribed to topic:", MQTT_TOPIC)
        client.subscribe(MQTT_TOPIC)
    else:
        print("Connection failed")

def on_message(client, userdata, msg):

    global status
    global fall_count
    global last_event_time
    global last_alert_time

    received_status = msg.payload.decode()

    print("MQTT Message Received:", received_status)

    status = received_status

    if status == "FALL":

        fall_count += 1

        last_event_time = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        history.append({
            "time": last_event_time,
            "status": status
        })

        current_time = time.time()

        if current_time - last_alert_time > ALERT_COOLDOWN:

            message = (
                "🚨 FALL DETECTED!\n"
                f"Time: {last_event_time}"
            )

            send_telegram_alert(message)

            last_alert_time = current_time

# ==============================
# START MQTT THREAD
# ==============================

def start_mqtt():

    print("Starting MQTT thread...")

    client = mqtt.Client()

    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(
            MQTT_BROKER,
            MQTT_PORT,
            60
        )

        client.loop_forever()

    except Exception as e:
        print("MQTT Error:", e)

mqtt_thread = threading.Thread(
    target=start_mqtt
)

mqtt_thread.daemon = True
mqtt_thread.start()

# ==============================
# FLASK APP
# ==============================

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/data")
def data():

    return jsonify({

        "status": status,
        "fall_count": fall_count,
        "last_event": last_event_time,
        "history": history[-10:]

    })

# ==============================
# RUN SERVER
# ==============================

if __name__ == "__main__":

    print("Starting Flask server...")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )