from mfrc522 import MFRC522
import time

# NodeMCU Pin Mapping
# D5 = 14
# D7 = 13
# D6 = 12
# D1 = 5
# D2 = 4

rdr = MFRC522(
    14,  # SCK  (D5)
    13,  # MOSI (D7)
    12,  # MISO (D6)
    5,   # RST  (D1)
    4    # CS   (D2)
)

print("Scan RFID card...")

while True:
    (stat, tag_type) = rdr.request(rdr.REQIDL)

    if stat == rdr.OK:
        (stat, raw_uid) = rdr.anticoll()

        if stat == rdr.OK:
            uid = "".join(["%02X" % i for i in raw_uid])
            print("Card UID:", uid)
            time.sleep(2)
