import network
import time
from umqtt.simple import MQTTClient

# ---------------- WIFI ----------------
ssid = "RCA"
password = "@RcaNyabihu2023"

station = network.WLAN(network.STA_IF)
station.active(True)
station.connect(ssid, password)

print("Connecting to WiFi...")
while not station.isconnected():
    time.sleep(1)

print("WiFi Connected:", station.ifconfig())

# ---------------- MQTT ----------------
MQTT_HOST = "broker.benax.rw"
MQTT_PORT = 1883

client = MQTTClient(
    client_id="esp8266_winny01",  # change winny01 to your team_id
    server=MQTT_HOST,
    port=MQTT_PORT
)

print("Connecting to MQTT...")
client.connect()

print("MQTT Connected Successfully!")

client.publish("test/topic", "Hello from ESP8266 Winny ")
print("Test message sent!")
