const express = require("express");
const mqtt = require("mqtt");
const WebSocket = require("ws");
const cors = require("cors");

const app = express();
app.use(express.json());
app.use(cors());

// ---------------- CONFIG ----------------
const TEAM_ID = "winny01";
const BASE_TOPIC = `rfid/${TEAM_ID}/card/`;
const MQTT_HOST = "mqtt://broker.benax.rw";
const MQTT_PORT = 1883;

// Store card balances (optional - for dashboard cache)
const cardBalances = new Map();

// ---------------- MQTT ----------------
const mqttClient = mqtt.connect(MQTT_HOST, { port: MQTT_PORT });

mqttClient.on("connect", () => {
    console.log("✅ Connected to MQTT broker");
    
    mqttClient.subscribe(BASE_TOPIC + "status", (err) => {
        if (!err) console.log("✅ Subscribed to rfid/winny01/card/status");
    });
    
    mqttClient.subscribe(BASE_TOPIC + "balance", (err) => {
        if (!err) console.log("✅ Subscribed to rfid/winny01/card/balance");
    });
});

mqttClient.on("error", (err) => {
    console.error("MQTT Error:", err);
});

mqttClient.on("message", (topic, message) => {
    try {
        const msgStr = message.toString();
        console.log(`📨 MQTT received [${topic}]: ${msgStr}`);
        
        const data = JSON.parse(msgStr);
        
        // Cache balance for dashboard
        if (topic.includes("balance")) {
            cardBalances.set(data.uid, data.new_balance);
        } else if (topic.includes("status")) {
            cardBalances.set(data.uid, data.balance);
        }
        
        // Broadcast to WebSocket clients
        wss.clients.forEach((client) => {
            if (client.readyState === WebSocket.OPEN) {
                client.send(msgStr);
            }
        });
    } catch (e) {
        console.error("Error processing MQTT message:", e);
    }
});

// ---------------- WebSocket ----------------
const wss = new WebSocket.Server({ port: 8081 });
console.log("✅ WebSocket server running on port 8081");

wss.on("connection", (ws) => {
    console.log("🌐 New WebSocket client connected");
    
    // Send cached balances to new client
    cardBalances.forEach((balance, uid) => {
        ws.send(JSON.stringify({ uid, balance, new_balance: balance }));
    });
});

// ---------------- HTTP Endpoints ----------------
app.post("/topup", (req, res) => {
    const { uid, amount } = req.body;
    
    if (!uid || !amount) {
        return res.status(400).json({ error: "UID and amount required" });
    }
    
    console.log(`💰 Top-up request: ${uid} +${amount}`);
    
    // Publish to MQTT
    mqttClient.publish(
        BASE_TOPIC + "topup",
        JSON.stringify({ uid, amount })
    );
    
    res.json({ 
        success: true, 
        message: "Top-up command sent to ESP8266",
        uid,
        amount
    });
});

app.get("/health", (req, res) => {
    res.json({ 
        status: "running", 
        team: TEAM_ID,
        topics: {
            status: BASE_TOPIC + "status",
            topup: BASE_TOPIC + "topup",
            balance: BASE_TOPIC + "balance"
        }
    });
});
app.use(express.static('public'));

// ---------------- Start Server ----------------
const HTTP_PORT = 3000;
app.listen(HTTP_PORT, () => {
    console.log(`✅ HTTP server running on port ${HTTP_PORT}`);
    console.log(`🎯 Team ID: ${TEAM_ID}`);
    console.log(`📋 Endpoints:`);
    console.log(`   POST http://localhost:${HTTP_PORT}/topup`);
    console.log(`   GET  http://localhost:${HTTP_PORT}/health`);
    console.log(`🔌 WebSocket: ws://localhost:8081`);
});