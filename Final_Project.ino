#include <WiFi.h>
#include <PubSubClient.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include "soc/soc.h"
#include "soc/rtc_cntl_reg.h"

// WiFi
const char* ssid = "Freebox-36FE7C";
const char* password = "tzfmbqrdr3qnwv36qkrnf4";

// MQTT
const char* mqtt_server = "broker.hivemq.com";

// Objects
WiFiClient espClient;
PubSubClient client(espClient);
Adafruit_MPU6050 mpu;

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

// Fall threshold
float threshold = 12.0;

void connectMQTT() {
  while (!client.connected()) {
    Serial.print("Connecting to MQTT...");

    if (client.connect("ESP32_FALL_CLIENT")) {
      Serial.println("Connected!");
      client.publish("fall/status", "ESP32 Connected");
    } else {
      Serial.print("Failed, rc=");
      Serial.print(client.state());
      Serial.println(" retrying...");
      delay(2000);
    }
  }
}

void setup() {
  Serial.begin(115200);

  // Disable brownout
  WRITE_PERI_REG(RTC_CNTL_BROWN_OUT_REG, 0);

  Wire.begin(21, 23);

  // OLED
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED failed");
    while (1);
  }

  display.clearDisplay();
  display.setTextSize(2);
  display.setTextColor(WHITE);

  // MPU6050
  if (!mpu.begin()) {
    Serial.println("MPU6050 failed");
    while (1);
  }

  Serial.println("MPU6050 ready");

  // WiFi
  Serial.println("Connecting to WiFi...");
  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi Connected");

  // MQTT
  client.setServer(mqtt_server, 1883);
  connectMQTT();
}

void loop() {

  if (!client.connected()) {
    connectMQTT();
  }

  client.loop();

  sensors_event_t a, g, temp;
  mpu.getEvent(&a, &g, &temp);

  float acceleration =
    sqrt(a.acceleration.x * a.acceleration.x +
         a.acceleration.y * a.acceleration.y +
         a.acceleration.z * a.acceleration.z);

  Serial.print("Acceleration: ");
  Serial.println(acceleration);

  display.clearDisplay();

  if (acceleration > threshold) {

    Serial.println("FALL detected!");

    display.setCursor(10, 20);
    display.print("FALL");

    client.publish("fall/status", "FALL");

  } else {

    display.setCursor(20, 20);
    display.print("OK");

    client.publish("fall/status", "OK");
  }

  display.display();

  delay(2000);
}