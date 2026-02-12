# RFID Card Top-Up System - Team winny01

## 📋 Project Information
- **Team ID:** winny01
- **Student Name:** ATUMANYIRE Winny Darlen
- **Course:** Introduction to Linux
- **Instructor:** Gabriel BAZIRAMWABO
- **Date:** February 13, 2026

## 🔗 LIVE DASHBOARD URL
- Local Backend: [http://localhost:3000](http://localhost:3000)  
- VPS Backend: [http://157.173.101.159:3000](http://157.173.101.159:3000)  
- VPS Frontend (Static HTML): [http://157.173.101.159:9204/index.html]

> Note: Use the VPS URLs to access the system from any computer.

## 🏗️ System Architecture
┌─────────────┐ MQTT ┌─────────────┐ HTTP ┌─────────────┐
│ ESP8266 │◄──────►│ Backend │◄──────►│ Dashboard │
│ + RC522 │ 1883 │ (Node.js) │ 3000 │ (Browser) │
└─────────────┘ └─────────────┘ └─────────────┘
▲
│ WebSocket (8081)
▼
┌─────────────┐
│ WebSocket │
│ Clients │
└─────────────┘


## 📡 MQTT Topics (Team winny01)
| Topic | Direction | Payload Example |
|-------|----------|----------------|
| `rfid/winny01/card/status` | ESP → Backend | `{"uid": "E264B20135", "balance": 1234567890}` |
| `rfid/winny01/card/topup`  | Backend → ESP | `{"uid": "E264B20135", "amount": 500}` |
| `rfid/winny01/card/balance`| ESP → Backend | `{"uid": "E264B20135", "new_balance": 1234568390}` |

## 🔧 Hardware Setup

### Components Used
- ESP8266 (NodeMCU)
- RC522 RFID Reader
- RFID Cards/Tags
- Breadboard & Jumper Wires

### Wiring Diagram
| RC522 Pin | ESP8266 Pin | GPIO  |
|-----------|-------------|-------|
| SDA (SS)  | D2          | GPIO4 |
| SCK       | D5          | GPIO14|
| MOSI      | D7          | GPIO13|
| MISO      | D6          | GPIO12|
| RST       | D1          | GPIO5 |
| 3.3V      | 3.3V        | -     |
| GND       | GND         | -     |

## 💻 Software Setup

### 1. ESP8266 Setup
```python
# Upload to ESP8266 using mpremote or Thonny
# Configure WiFi credentials in main.py:
SSID = "RCA"
PASSWORD = "@RcaNyabiru2023"
TEAM_ID = "winny01"
2. Backend Setup (Node.js)
# Install dependencies
npm install

# Run Node.js server continuously using nohup
nohup node server.js > server.log 2>&1 &

# Check logs
tail -f server.log
3. Frontend Setup (Static HTML)
# Serve frontend on port 9204
nohup python3 -m http.server 9204 > frontend.log 2>&1 &
Both servers will now run continuously in the background, even if the terminal is closed.

📸 Screenshots
![alt text](image.png)