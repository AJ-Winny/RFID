import network
import time

ssid = "RCA"
password = "@RcaNyabihu2023"

station = network.WLAN(network.STA_IF)
station.active(True)
station.connect(ssid, password)

print("Connecting to WiFi...")

while not station.isconnected():
    time.sleep(1)
    print("...")

print("Connected!")
print("IP Address:", station.ifconfig())
