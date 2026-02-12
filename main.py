from mfrc522 import MFRC522
from umqtt.simple import MQTTClient
import network
import time
import json
from machine import Pin

# ---------------- CONFIG ----------------
TEAM_ID = "winny01"
BASE_TOPIC = "rfid/" + TEAM_ID + "/card/"

MQTT_HOST = "broker.benax.rw"
MQTT_PORT = 1883

SSID = "RCA"
PASSWORD = "@RcaNyabiru2023"

# Balance storage
balances = {}

# ---------------- WIFI ----------------
station = network.WLAN(network.STA_IF)
station.active(True)
station.connect(SSID, PASSWORD)
print("Connecting to WiFi...")
while not station.isconnected():
    time.sleep(1)
print(f"✅ WiFi Connected: {station.ifconfig()[0]}")

# ---------------- MQTT ----------------
def on_message(topic, msg):
    try:
        data = json.loads(msg)
        uid = data["uid"]
        amount = data["amount"]
        
        current_balance = balances.get(uid, 0)
        new_balance = current_balance + amount
        balances[uid] = new_balance
        
        payload = json.dumps({
            "uid": uid,
            "new_balance": new_balance
        })
        client.publish(BASE_TOPIC + "balance", payload)
        print(f"💰 Top-up: {uid} +{amount} = {new_balance}")
    except Exception as e:
        print(f"❌ Error: {e}")

client = MQTTClient(f"esp_{TEAM_ID}", MQTT_HOST, port=MQTT_PORT)
client.set_callback(on_message)
print("Connecting to MQTT...")
client.connect()
client.subscribe(BASE_TOPIC + "topup")
print(f"✅ Subscribed to: {BASE_TOPIC}topup")

# ---------------- RFID ----------------
# THIS IS THE KEY FIX - Use positional arguments, NOT keywords!
# Your library expects: MFRC522(sck, mosi, miso, rst, cs)
rdr = MFRC522(
    14,  # SCK  (D5)
    13,  # MOSI (D7)
    12,  # MISO (D6)
    5,   # RST  (D1)
    4    # CS   (D2)
)

print("\n" + "="*50)
print(f"🚀 RFID Top-Up Ready - Team: {TEAM_ID}")
print("="*50 + "\n")

# Card tracking to prevent spam
last_card_uid = None
last_card_time = 0
CARD_COOLDOWN = 3  # seconds
card_present = False

while True:
    client.check_msg()
    
    try:
        (stat, tag_type) = rdr.request(rdr.REQIDL)
        
        if stat == rdr.OK:
            # Card is present
            if not card_present:
                (stat, raw_uid) = rdr.anticoll()
                if stat == rdr.OK:
                    uid = "".join(["%02X" % i for i in raw_uid])
                    current_time = time.time()
                    
                    # Only process if it's a new card or enough time passed
                    if uid != last_card_uid or (current_time - last_card_time > CARD_COOLDOWN):
                        print(f"\n📱 Card detected: {uid}")
                        
                        current_balance = balances.get(uid, 0)
                        payload = json.dumps({
                            "uid": uid,
                            "balance": current_balance
                        })
                        client.publish(BASE_TOPIC + "status", payload)
                        print(f"📤 Status: Balance {current_balance}")
                        
                        last_card_uid = uid
                        last_card_time = current_time
                    
                    card_present = True
        else:
            # No card present
            card_present = False
            time.sleep_ms(200)
            
    except Exception as e:
        print(f"❌ RFID Error: {e}")
        time.sleep(1)