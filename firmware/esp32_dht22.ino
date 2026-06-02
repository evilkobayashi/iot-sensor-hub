#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>
#include "config.h"

DHT dht(DHT_PIN, DHT22);
WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

void connectWiFi() {
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) { delay(500); }
}

void connectMQTT() {
  while (!mqtt.connected()) {
    mqtt.connect(NODE_ID);
    delay(1000);
  }
}

void setup() {
  Serial.begin(115200);
  dht.begin();
  connectWiFi();
  mqtt.setServer(MQTT_BROKER, MQTT_PORT);
}

void loop() {
  if (!mqtt.connected()) connectMQTT();
  mqtt.loop();

  float temp = dht.readTemperature();
  float hum  = dht.readHumidity();

  if (!isnan(temp)) {
    String topic = String("sensors/") + LOCATION + "/" + NODE_ID + "/temperature";
    mqtt.publish(topic.c_str(), String(temp, 1).c_str());
  }
  if (!isnan(hum)) {
    String topic = String("sensors/") + LOCATION + "/" + NODE_ID + "/humidity";
    mqtt.publish(topic.c_str(), String(hum, 1).c_str());
  }

  delay(INTERVAL_MS);
}
