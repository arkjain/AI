from fastapi import FastAPI, APIRouter, HTTPException, BackgroundTasks
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import asyncio
import numpy as np
import pandas as pd
from scapy.all import *
from scapy.layers.inet import IP, TCP, UDP, ICMP
import json
import random
import torch
import torch.nn as nn
from sklearn.preprocessing import StandardScaler
from collections import defaultdict

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="AI Threat Detection System", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Global variables for ML model and data processing
lstm_model = None
scaler = StandardScaler()
threat_cache = defaultdict(list)
is_monitoring = False

# Pydantic Models
class NetworkPacket(BaseModel):
    id: str = Field(default=None)
    timestamp: datetime = Field(default=None)
    
    def __init__(self, **data):
        if 'id' not in data or data['id'] is None:
            data['id'] = str(uuid.uuid4())
        if 'timestamp' not in data or data['timestamp'] is None:
            data['timestamp'] = datetime.now(timezone.utc)
        super().__init__(**data)
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: str
    packet_size: int
    flags: Optional[str] = None
    payload_length: int
    is_anomaly: bool = False
    anomaly_score: float = 0.0

class NetworkPacketCreate(BaseModel):
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: str
    packet_size: int
    flags: Optional[str] = None
    payload_length: int

class ThreatAlert(BaseModel):
    id: str = Field(default=None)
    timestamp: datetime = Field(default=None)
    
    def __init__(self, **data):
        if 'id' not in data or data['id'] is None:
            data['id'] = str(uuid.uuid4())
        if 'timestamp' not in data or data['timestamp'] is None:
            data['timestamp'] = datetime.now(timezone.utc)
        super().__init__(**data)
    alert_type: str  # "high_anomaly", "suspicious_pattern", "port_scan"
    severity: str  # "low", "medium", "high", "critical"
    description: str
    src_ip: str
    dst_ip: Optional[str] = None
    details: Dict[str, Any] = {}
    resolved: bool = False

class ThreatStats(BaseModel):
    total_packets: int
    anomaly_count: int
    active_alerts: int
    top_threats: List[Dict[str, Any]]
    anomaly_rate: float

# LSTM Model for Anomaly Detection
class LSTMAnomaly(nn.Module):
    def __init__(self, input_size=6, hidden_size=50, num_layers=2, output_size=1):
        super(LSTMAnomaly, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.dropout = nn.Dropout(0.2)
        self.fc = nn.Linear(hidden_size, output_size)
        self.sigmoid = nn.Sigmoid()
        
    def forward(self, x):
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size)
        
        out, _ = self.lstm(x, (h0, c0))
        out = self.dropout(out[:, -1, :])
        out = self.fc(out)
        return self.sigmoid(out)

def initialize_model():
    """Initialize and return a pre-trained LSTM model"""
    global lstm_model, scaler
    
    # Create model instance
    lstm_model = LSTMAnomaly(input_size=6, hidden_size=50, num_layers=2)
    
    # Generate some synthetic training data for demonstration
    np.random.seed(42)
    normal_data = np.random.normal(0, 1, (1000, 6))
    anomaly_data = np.random.normal(3, 2, (100, 6))  # Anomalies have different distribution
    
    # Fit scaler on normal data
    scaler.fit(normal_data)
    
    # For demo purposes, we'll use a simple threshold-based approach
    # In a real implementation, you would train the LSTM on historical data
    print("LSTM model initialized successfully")

def extract_features(packet_data):
    """Extract features from network packet for ML model"""
    features = [
        packet_data.get('src_port', 0),
        packet_data.get('dst_port', 0), 
        packet_data.get('packet_size', 0),
        packet_data.get('payload_length', 0),
        hash(packet_data.get('src_ip', '')) % 1000,  # Simple IP hash
        hash(packet_data.get('dst_ip', '')) % 1000   # Simple IP hash
    ]
    return np.array(features).reshape(1, -1)

def predict_anomaly(packet_data):
    """Predict if a packet is anomalous using the LSTM model"""
    global lstm_model, scaler
    
    if lstm_model is None:
        initialize_model()
    
    try:
        features = extract_features(packet_data)
        features_scaled = scaler.transform(features)
        
        # For demo, use simple threshold-based detection
        # In reality, you'd use the trained LSTM model
        score = np.random.random()  # Random score for demo
        
        # Simple heuristics for demonstration
        if packet_data.get('dst_port') in [22, 80, 443, 3389]:  # Common ports
            score *= 0.5
        if packet_data.get('packet_size', 0) > 1500:  # Large packets
            score *= 1.5
        if packet_data.get('src_port') == packet_data.get('dst_port'):  # Same port
            score *= 2.0
            
        is_anomaly = score > 0.7
        return is_anomaly, float(score)
    
    except Exception as e:
        print(f"Error in anomaly prediction: {e}")
        return False, 0.0

def generate_network_traffic():
    """Generate simulated network traffic using Scapy-like data structures"""
    protocols = ['TCP', 'UDP', 'ICMP']
    common_ports = [22, 80, 443, 3389, 8080, 8443, 53, 25, 21, 23]
    suspicious_ports = [1234, 4444, 6666, 31337, 12345]
    
    # Internal network ranges
    internal_ips = [f"192.168.1.{i}" for i in range(1, 255)]
    external_ips = [f"203.0.113.{i}" for i in range(1, 100)]
    
    packets = []
    
    for _ in range(50):  # Generate 50 packets per batch
        # 80% normal traffic, 20% potentially suspicious
        is_suspicious = random.random() < 0.2
        
        if is_suspicious:
            # Generate suspicious traffic patterns
            src_ip = random.choice(external_ips)
            dst_ip = random.choice(internal_ips)
            dst_port = random.choice(suspicious_ports + common_ports)
            packet_size = random.randint(1500, 8000)  # Larger packets
        else:
            # Generate normal traffic
            src_ip = random.choice(internal_ips + external_ips)
            dst_ip = random.choice(internal_ips + external_ips)
            dst_port = random.choice(common_ports)
            packet_size = random.randint(64, 1500)
        
        protocol = random.choice(protocols)
        src_port = random.randint(1024, 65535)
        payload_length = max(0, packet_size - 40)  # Subtract header size
        
        packet_data = {
            'src_ip': src_ip,
            'dst_ip': dst_ip,
            'src_port': src_port,
            'dst_port': dst_port,
            'protocol': protocol,
            'packet_size': packet_size,
            'payload_length': payload_length,
            'flags': 'SYN' if protocol == 'TCP' else None
        }
        
        packets.append(packet_data)
    
    return packets

async def process_packet_batch(packets_data):
    """Process a batch of packets and detect anomalies"""
    processed_packets = []
    alerts = []
    
    for packet_data in packets_data:
        # Predict anomaly
        is_anomaly, anomaly_score = predict_anomaly(packet_data)
        
        # Create packet object
        packet = NetworkPacket(
            **packet_data,
            is_anomaly=is_anomaly,
            anomaly_score=anomaly_score
        )
        
        # Store in database
        await db.network_packets.insert_one(packet.dict())
        processed_packets.append(packet)
        
        # Create alert if high anomaly score
        if anomaly_score > 0.8:
            alert = ThreatAlert(
                alert_type="high_anomaly",
                severity="high" if anomaly_score > 0.9 else "medium",
                description=f"High anomaly score detected from {packet.src_ip}",
                src_ip=packet.src_ip,
                dst_ip=packet.dst_ip,
                details={
                    "anomaly_score": anomaly_score,
                    "packet_id": packet.id,
                    "protocol": packet.protocol,
                    "dst_port": packet.dst_port
                }
            )
            
            await db.threat_alerts.insert_one(alert.dict())
            alerts.append(alert)
    
    return processed_packets, alerts

async def continuous_monitoring():
    """Background task for continuous network monitoring"""
    global is_monitoring
    
    while is_monitoring:
        try:
            # Generate network traffic
            packets = generate_network_traffic()
            
            # Process packets
            processed_packets, alerts = await process_packet_batch(packets)
            
            print(f"Processed {len(processed_packets)} packets, generated {len(alerts)} alerts")
            
            # Wait before next batch
            await asyncio.sleep(5)  # Process every 5 seconds
            
        except Exception as e:
            print(f"Error in monitoring loop: {e}")
            await asyncio.sleep(10)

# API Routes
@api_router.get("/")
async def root():
    return {"message": "AI Threat Detection System API", "status": "running"}

@api_router.post("/monitoring/start")
async def start_monitoring(background_tasks: BackgroundTasks):
    """Start network monitoring"""
    global is_monitoring
    
    if is_monitoring:
        return {"message": "Monitoring already active"}
    
    is_monitoring = True
    background_tasks.add_task(continuous_monitoring)
    return {"message": "Network monitoring started"}

@api_router.post("/monitoring/stop")
async def stop_monitoring():
    """Stop network monitoring"""
    global is_monitoring
    is_monitoring = False
    return {"message": "Network monitoring stopped"}

@api_router.get("/monitoring/status")
async def get_monitoring_status():
    """Get current monitoring status"""
    return {"monitoring": is_monitoring}

@api_router.get("/packets/recent", response_model=List[NetworkPacket])
async def get_recent_packets(limit: int = 100):
    """Get recent network packets"""
    packets = await db.network_packets.find().sort("timestamp", -1).limit(limit).to_list(limit)
    return [NetworkPacket(**packet) for packet in packets]

@api_router.get("/alerts/active", response_model=List[ThreatAlert])
async def get_active_alerts():
    """Get active threat alerts"""
    alerts = await db.threat_alerts.find({"resolved": False}).sort("timestamp", -1).to_list(50)
    return [ThreatAlert(**alert) for alert in alerts]

@api_router.get("/alerts/all", response_model=List[ThreatAlert])
async def get_all_alerts(limit: int = 100):
    """Get all threat alerts"""
    alerts = await db.threat_alerts.find().sort("timestamp", -1).limit(limit).to_list(limit)
    return [ThreatAlert(**alert) for alert in alerts]

@api_router.put("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str):
    """Mark an alert as resolved"""
    result = await db.threat_alerts.update_one(
        {"id": alert_id},
        {"$set": {"resolved": True}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return {"message": "Alert marked as resolved"}

@api_router.get("/statistics", response_model=ThreatStats)
async def get_threat_statistics():
    """Get threat detection statistics"""
    # Count total packets
    total_packets = await db.network_packets.count_documents({})
    
    # Count anomalies
    anomaly_count = await db.network_packets.count_documents({"is_anomaly": True})
    
    # Count active alerts
    active_alerts = await db.threat_alerts.count_documents({"resolved": False})
    
    # Get top threat sources
    pipeline = [
        {"$match": {"is_anomaly": True}},
        {"$group": {"_id": "$src_ip", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 5}
    ]
    
    top_threats_cursor = db.network_packets.aggregate(pipeline)
    top_threats = await top_threats_cursor.to_list(5)
    
    top_threats_formatted = [
        {"ip": threat["_id"], "threat_count": threat["count"]}
        for threat in top_threats
    ]
    
    anomaly_rate = (anomaly_count / total_packets * 100) if total_packets > 0 else 0.0
    
    return ThreatStats(
        total_packets=total_packets,
        anomaly_count=anomaly_count,
        active_alerts=active_alerts,
        top_threats=top_threats_formatted,
        anomaly_rate=round(anomaly_rate, 2)
    )

@api_router.delete("/data/reset")
async def reset_all_data():
    """Reset all collected data (for testing purposes)"""
    await db.network_packets.delete_many({})
    await db.threat_alerts.delete_many({})
    return {"message": "All data reset successfully"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    """Initialize the ML model on startup"""
    initialize_model()
    logger.info("AI Threat Detection System started successfully")

@app.on_event("shutdown")
async def shutdown_db_client():
    global is_monitoring
    is_monitoring = False
    client.close()