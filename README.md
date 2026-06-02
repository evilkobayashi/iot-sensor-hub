# iot-sensor-hub

MQTT-based IoT sensor aggregation platform. Collects temperature, humidity, presence, and custom sensor data from ESP32/Arduino nodes, stores it in SQLite, and displays a live web dashboard.

## Problem

Industrial environments, farms, schools, and warehouses need to monitor environmental conditions in multiple locations without expensive commercial platforms. This stack runs on a Raspberry Pi or any low-cost Linux machine and supports dozens of sensor nodes over WiFi.

## Architecture

```
[ESP32 node 1] ──MQTT──┐
[ESP32 node 2] ──MQTT──┤──► [Mosquitto broker] ──► [Python subscriber]
[Arduino node] ──MQTT──┘                                    │
                                                            ▼
                                                       SQLite DB
                                                            │
                                                            ▼
                                              [FastAPI + live dashboard]
                                              http://hub-ip:8000
```

## Features

- Supports multiple sensor nodes (ESP32, Arduino + ESP8266, Raspberry Pi Pico W)
- Collects temperature, humidity, motion, light, CO2, custom values
- Live dashboard with per-node charts (Chart.js, SSE updates)
- Configurable alert thresholds (e.g. temp > 35°C → alert)
- 30-day history retention with hourly averages
- MQTT topic schema: `sensors/{location}/{node_id}/{metric}`
- Docker Compose: broker + backend + dashboard in one command

## Sensor firmware (ESP32 — temperature + humidity)

```cpp
#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>

// See firmware/esp32_dht22/esp32_dht22.ino
// Publishes to: sensors/sala01/node01/temperature
//               sensors/sala01/node01/humidity
```

## Quick start — hub

```bash
git clone https://github.com/evilkobayashi/iot-sensor-hub
cd iot-sensor-hub
cp .env.example .env
docker compose up -d
# dashboard at http://localhost:8000
```

## Quick start — sensor node

1. Open `firmware/esp32_dht22/esp32_dht22.ino` in Arduino IDE
2. Edit `config.h`: set your WiFi SSID, MQTT broker IP, location, node ID
3. Upload to ESP32
4. Watch data appear in the dashboard

## MQTT topic schema

```
sensors/{location}/{node_id}/temperature   → float (°C)
sensors/{location}/{node_id}/humidity      → float (%)
sensors/{location}/{node_id}/motion        → 0 or 1
sensors/{location}/{node_id}/co2           → int (ppm)
sensors/{location}/{node_id}/custom        → JSON string
```

## Real-world use cases

- **Greenhouses / farms**: monitor temperature and humidity across zones
- **Server rooms**: alert when temperature exceeds safe threshold
- **Schools**: presence detection per classroom for automated HVAC
- **Factories**: CO2 and temperature monitoring for worker safety compliance
- **Cold storage**: continuous logging for food safety audits

## Hardware per node

| Component | Purpose |
|-----------|---------|
| ESP32 DevKit | WiFi + MQTT client |
| DHT22 | Temperature + humidity |
| HC-SR501 (optional) | PIR motion sensor |
| MQ-135 (optional) | CO2 / air quality |

## Stack

`Python 3.10+` `FastAPI` `Mosquitto MQTT` `SQLite` `ESP32 Arduino` `Docker`
