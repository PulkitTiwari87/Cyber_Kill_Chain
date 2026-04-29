import asyncio
import json
from collections import defaultdict
from typing import List, Dict

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from uvicorn import run

from models import AnalyzedEvent, KillChainMetrics
from wazuh_client import WazuhSIEMClient
from classifier import KillChainClassifier

app = FastAPI(title="Cyber Attack Kill Chain Analysis API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global State
active_connections: List[WebSocket] = []
events_history: List[AnalyzedEvent] = []
severity_distribution: Dict[str, int] = defaultdict(int)

# Initialize modules
wazuh_client = WazuhSIEMClient(use_simulator=True) # Switched to True to simulate attack!
classifier = KillChainClassifier()

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(polling_loop())

async def polling_loop():
    print("Started Wazuh Polling Background Task...")
    while True:
        try:
            alerts = wazuh_client.fetch_recent_alerts()
            if alerts:
                for alert in alerts:
                    # Classify event
                    prediction = classifier.predict_stage(alert)
                    
                    analyzed = AnalyzedEvent(
                        alert=alert,
                        kill_chain_stage=prediction["stage"],
                        probability_score=prediction["probability"],
                        ioc_matched=prediction["ioc_matched"],
                        recommended_action=prediction["recommendation"]
                    )
                    
                    # Update State
                    events_history.append(analyzed)
                    # Keep latest 100 events
                    if len(events_history) > 100:
                        events_history.pop(0)
                        
                    severity_label = "Low"
                    if alert.rule_level >= 12: severity_label = "Critical"
                    elif alert.rule_level >= 8: severity_label = "High"
                    elif alert.rule_level >= 4: severity_label = "Medium"
                    
                    severity_distribution[severity_label] += 1

                # Calculate current metrics / probabilities
                metrics = calculate_metrics()
                
                # Broadcast
                await broadcast_data(metrics)
                
        except Exception as e:
            print(f"Error in polling loop: {e}")
            
        await asyncio.sleep(2) # Polling interval

def calculate_metrics() -> KillChainMetrics:
    if not events_history:
        return KillChainMetrics(
            current_stage="Safe",
            stage_probabilities={"Reconnaissance": 0, "Exploitation": 0, "Installation": 0, "Command & Control": 0, "Actions on Objectives": 0},
            total_events=0,
            severity_distribution={},
            recent_events=[]
        )
        
    latest_event = events_history[-1]
    
    # Calculate probabilities based on recent frequency (pseudo-Markov transition based on observed states)
    recent_stages = [e.kill_chain_stage for e in events_history[-20:]]
    total_recent = len(recent_stages)
    
    probs = {}
    for stage in ["Reconnaissance", "Weaponization", "Delivery", "Exploitation", "Installation", "Command & Control", "Actions on Objectives"]:
        count = recent_stages.count(stage)
        probs[stage] = round((count / total_recent) * 100, 1) if total_recent > 0 else 0
        
    # Inject a slight heuristic if the latest event is highly severe
    if latest_event.kill_chain_stage in probs:
        probs[latest_event.kill_chain_stage] = min(100, probs[latest_event.kill_chain_stage] + 20)
        
    return KillChainMetrics(
        current_stage=latest_event.kill_chain_stage,
        stage_probabilities=probs,
        total_events=len(events_history),
        severity_distribution=dict(severity_distribution),
        recent_events=events_history[-15:] # Send last 15 to frontend
    )

async def broadcast_data(metrics: KillChainMetrics):
    dead_connections = []
    # Using Pydantic v2 compatible model_dump_json
    payload = metrics.model_dump_json()
    for connection in active_connections:
        try:
            await connection.send_text(payload)
        except Exception:
            dead_connections.append(connection)
            
    for connection in dead_connections:
        active_connections.remove(connection)

@app.websocket("/ws/stream")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        # Send initial state immediately
        await websocket.send_text(calculate_metrics().model_dump_json())
        while True:
            await websocket.receive_text() # Keep connection open
    except WebSocketDisconnect:
        active_connections.remove(websocket)

if __name__ == "__main__":
    run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
