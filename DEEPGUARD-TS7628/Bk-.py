
import asyncio
import json
import logging
from datetime import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any


from config_manager import settings, setup_logging
from security_auth import verify_admin_token, SecurityContext
from ml_engine import DeepLearningEnsemble, ThreatPrediction
from iot_ingestion import IoTStreamManager
from database import SOCDatabase, AlertLog

logger = setup_logging()


app = FastAPI(
    title="AEGIS.OS Smart City SOC",
    description="Backend API for Deep Learning Anomaly Detection Dashboard",
    version="9.0.1"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.mount("/static", StaticFiles(directory="static"), name="static")


ai_engine = DeepLearningEnsemble()
iot_streamer = IoTStreamManager()
db = SOCDatabase()

class ConnectionManager:
    """Manages active WebSocket connections to the SOC Dashboards."""
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"New Dashboard connected. Total active: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info("Dashboard disconnected.")

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Failed to send to websocket: {e}")
                self.disconnect(connection)

manager = ConnectionManager()

@app.on_event("startup")
async def startup_event():
    """Boot sequence for the backend container."""
    logger.info("Initializing AEGIS.OS Backend Subsystems...")
    db.connect()
    ai_engine.load_weights("lstm_v9_production.pt")
    
    
    asyncio.create_task(iot_streamer.start_streaming())
   
    asyncio.create_task(analysis_loop())

async def analysis_loop():
    """Continuous loop fetching IoT data, running AI inference, and broadcasting results."""
    logger.info("Starting Deep Learning Inference Loop...")
    while True:
        try:
           
            raw_packet = await iot_streamer.get_next_packet()
            
            
            prediction = ai_engine.analyze_packet(raw_packet)
            
         
            if prediction.is_threat and prediction.confidence >= settings.AI_CONFIDENCE_THRESHOLD:
                db.log_alert(prediction)
                
                
                payload = {
                    "type": "THREAT_ALERT",
                    "data": {
                        "id": str(datetime.now().timestamp()),
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "type": prediction.attack_type,
                        "device": raw_packet.get("source_device", "Unknown Node"),
                        "severity": "CRITICAL" if prediction.confidence > 95 else "HIGH",
                        "action": prediction.recommended_action,
                        "confidence": prediction.confidence,
                        "shap_values": prediction.shap_explanations
                    }
                }
                await manager.broadcast(json.dumps(payload))
                
        except Exception as e:
            logger.error(f"Error in analysis loop: {e}")
            
        await asyncio.sleep(2.5) 

@app.websocket("/ws/dashboard")
async def websocket_endpoint(websocket: WebSocket):
    """Real-time data stream endpoint for the frontend React app."""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            
            logger.info(f"Received dashboard command: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.post("/api/v1/inject-attack", status_code=status.HTTP_202_ACCEPTED)
async def manual_attack_injection(
    payload: Dict[str, Any], 
    security: SecurityContext = Depends(verify_admin_token)
):
    """
    REST Endpoint allowing Admins to manually inject zero-day scenarios 
    to test the Deep Learning model's response.
    """
    attack_type = payload.get("attack_type", "Unknown Injection")
    logger.warning(f"ADMIN OVERRIDE: Injecting attack scenario -> {attack_type} by user {security.admin_id}")
    
  
    forced_prediction = ThreatPrediction(
        is_threat=True,
        confidence=99.9,
        attack_type=attack_type,
        recommended_action="Isolating Network Segment...",
        shap_explanations={"Volumetric Spike": 0.95, "Geo-Anomaly": 0.88}
    )
    
    db.log_alert(forced_prediction)
    
   
    await manager.broadcast(json.dumps({
        "type": "MANUAL_INJECTION",
        "data": {
            "id": str(datetime.now().timestamp()),
            "time": datetime.now().strftime("%H:%M:%S"),
            "type": attack_type,
            "device": "Core Firewall [INJECTED]",
            "severity": "CRITICAL",
            "action": "Immediate Quarantine"
        }
    }))
    
    return {"status": "success", "message": f"{attack_type} injected into processing queue."}

@app.get("/api/v1/health")
async def system_health():
    """Standard Kubernetes/Docker health check endpoint."""
    return {
        "status": "online",
        "ai_core": ai_engine.status,
        "database": db.status,
        "active_connections": len(manager.active_connections),
        "timestamp": datetime.now().isoformat()
    }