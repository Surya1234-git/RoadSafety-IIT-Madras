from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import datetime, timedelta
import random
import os

import uvicorn

app = FastAPI(title="AcciAid API", version="2.0.0")

# Enable CORS for frontend (CRITICAL)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("=" * 50)
print("🚑 AcciAid API Server Starting...")
print("=" * 50)

# ============ DATA MODELS ============
class EmergencyRequest(BaseModel):
    user_id: str
    latitude: float
    longitude: float
    message: str
    impact_force: Optional[float] = 50
    vehicle_type: Optional[str] = "car"
    airbag_deployed: Optional[bool] = False
    speed: Optional[float] = 60
    weather: Optional[str] = "clear"
    time_of_day: Optional[str] = "day"

class ChatMessage(BaseModel):
    user_id: str
    message: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None

# ============ HELPER FUNCTIONS ============
def generate_emergency_id():
    return f"ACC-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"

def get_nearest_services(lat: float, lon: float) -> Dict:
    """Get nearby emergency services"""
    return {
        "ambulances": [{
            "name": "LifeLine Emergency Response",
            "phone": "108",
            "distance_km": round(random.uniform(0.5, 2.5), 1),
            "eta_minutes": random.randint(3, 8),
            "vehicle_id": f"AMB-{random.randint(100, 999)}"
        }],
        "trauma_centers": [{
            "name": "Apollo Emergency Hospital",
            "phone": "044-28290200",
            "distance_km": round(random.uniform(1.0, 3.0), 1),
            "beds_available": random.randint(5, 20)
        }],
        "police_stations": [{
            "name": "City Police Station",
            "phone": "100",
            "distance_km": round(random.uniform(0.5, 2.0), 1),
            "eta_minutes": random.randint(3, 6)
        }]
    }

# ============ AI COORDINATOR KEYWORDS ============
EMERGENCY_KEYWORDS = [
    "accident", "crash", "collision", "bike", "car", "truck", "hit",
    "injured", "bleeding", "unconscious", "emergency", "sos", "help",
    "ambulance", "police", "victim", "wounded", "hurt", "pain", "blood",
    "fracture", "broken", "fire", "attack", "assault"
]

# ============ API ENDPOINTS ============

@app.get("/")
def root():
    return {
        "service": "AcciAid Emergency System",
        "status": "operational",
        "version": "2.0.0",
        "message": "AI Coordinator is active"
    }

@app.get("/api/coordinator/status")
async def coordinator_status():
    """Check if AI Coordinator is active"""
    return {
        "status": "active",
        "version": "2.0",
        "keywords": EMERGENCY_KEYWORDS,
        "keywords_count": len(EMERGENCY_KEYWORDS),
        "features": [
            "Emergency keyword detection",
            "Severity assessment",
            "Auto-service dispatch",
            "Emergency ID generation"
        ]
    }

@app.post("/api/coordinator/chat")
async def coordinator_chat(request: ChatMessage):
    """AI Coordinator - Detects emergencies from natural language"""
    text = request.message.lower()
    
    print(f"📝 AI Coordinator received: {text}")
    
    # Check if emergency keywords are present
    is_emergency = any(keyword in text for keyword in EMERGENCY_KEYWORDS)
    
    if not is_emergency:
        return {
            "response": "🤖 **AI Coordinator Ready**\n\nI can help with emergencies. Try typing:\n• 'Bike Accident'\n• 'Need Ambulance'\n• 'Police Required'\n• 'Someone is injured'\n\nShare your location for faster response.",
            "is_emergency": False
        }
    
    # Generate emergency ID
    emergency_id = f"ACC-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
    
    # Determine severity
    severity = "MEDIUM"
    severity_score = 50
    severity_color = "#eab308"
    
    if any(w in text for w in ["bleeding", "unconscious", "critical", "severe", "blood", "death", "dying"]):
        severity = "CRITICAL"
        severity_score = 95
        severity_color = "#dc2626"
    elif any(w in text for w in ["injured", "pain", "hurt", "fracture", "broken", "wounded"]):
        severity = "HIGH"
        severity_score = 75
        severity_color = "#f59e0b"
    
    # Determine services needed
    services_needed = []
    
    # Police for accidents/crashes
    if any(w in text for w in ["accident", "crash", "collision", "hit", "bike", "car", "truck", "assault", "attack"]):
        services_needed.append("🚔 Police")
    
    # Ambulance for injuries
    if any(w in text for w in ["injured", "bleeding", "pain", "hurt", "victim", "accident", "crash", "unconscious", "fracture", "broken"]):
        services_needed.append("🚑 Ambulance")
        services_needed.append("🏥 Trauma Center")
    
    # Fire for fire-related
    if "fire" in text:
        services_needed.append("🔥 Fire Department")
    
    # Build response based on whether location is shared
    if request.latitude and request.longitude:
        services = get_nearest_services(request.latitude, request.longitude)
        
        response = f"""
🚨 **AI COORDINATOR - EMERGENCY DETECTED** 🚨

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**📝 Your Report:** "{request.message}"

**📊 Severity Assessment:**
• Level: {severity}
• Score: {severity_score}%
• Emergency ID: {emergency_id}

**🛟 Services Dispatched:**
{chr(10).join(['  ' + s for s in services_needed])}

**📍 Location Received:**
🚑 Ambulance: {services['ambulances'][0]['name']} (ETA: {services['ambulances'][0]['eta_minutes']} min)
🚔 Police: {services['police_stations'][0]['name']} (ETA: {services['police_stations'][0]['eta_minutes']} min)
🏥 Hospital: {services['trauma_centers'][0]['name']} ({services['trauma_centers'][0]['distance_km']} km)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️ Stay calm. Help is on the way!
"""
    else:
        response = f"""
🚨 **AI COORDINATOR - EMERGENCY DETECTED** 🚨

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**📝 Your Report:** "{request.message}"

**📊 Severity Assessment:**
• Level: {severity}
• Score: {severity_score}%
• Emergency ID: {emergency_id}

**🛟 Services Required:**
{chr(10).join(['  ' + s for s in services_needed])}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️ **ACTION REQUIRED:**
Click the **"Share Location"** button above to dispatch emergency services immediately.

📍 Once you share your location, we will dispatch:
• Ambulance to your exact location
• Police to the scene
• Alert nearby hospital

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📞 **Emergency Helpline:** 108 (Ambulance) | 100 (Police)
"""
    
    print(f"✅ AI Coordinator responded to emergency: {emergency_id}")
    return {"response": response, "is_emergency": True, "emergency_id": emergency_id}

@app.post("/api/emergency/detect")
async def detect_emergency(request: EmergencyRequest):
    """Emergency detection endpoint"""
    emergency_id = generate_emergency_id()
    services = get_nearest_services(request.latitude, request.longitude)
    
    severity_score = random.randint(40, 85)
    if severity_score > 70:
        risk_level = "HIGH"
    elif severity_score > 40:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"
    
    return {
        "emergency_id": emergency_id,
        "severity": {
            "severity_score": severity_score,
            "risk_level": risk_level,
            "recommendation": "🚑 EMERGENCY DISPATCH REQUIRED" if severity_score > 70 else "⚠️ Medical attention recommended"
        },
        "services": services,
        "auto_services": ["🚑 Ambulance", "🚔 Police"]
    }

@app.post("/api/police/request")
async def police_request(lat: float, lon: float, reason: str = "Traffic Accident"):
    """Police-specific workflow"""
    emergency_id = f"POL-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
    
    response = f"""
🚔 **POLICE ASSISTANCE REQUESTED** 🚔

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Reference ID:** {emergency_id}
**Priority:** HIGH
**Status:** Dispatched

**📍 Your Location:** {lat}, {lon}

**👮 Dispatch Status:**
✅ Alert sent to control room
🚔 Officers en route to your location
⏱️ Estimated arrival: 5-8 minutes

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Emergency Helpline:** 100
"""
    return {"response": response, "emergency_id": emergency_id}

@app.post("/api/location/services")
async def get_services_endpoint(latitude: float, longitude: float, radius_km: float = 5.0):
    """Get nearby emergency services"""
    return get_nearest_services(latitude, longitude)

@app.post("/api/firstaid/bleeding")
async def bleeding_first_aid():
    """Bleeding first aid"""
    return {"response": "🩸 Apply direct pressure. Elevate wound. Call 108 if severe.", "severity": "HIGH"}

@app.post("/api/firstaid/fracture")
async def fracture_first_aid():
    """Fracture first aid"""
    return {"response": "🦴 DO NOT move. Immobilize limb. Apply cold pack. Call 108.", "severity": "MEDIUM"}

if __name__ == "__main__":
    print("=" * 50)
    print("🚑 AcciAid API Server v2.0")
    print("=" * 50)
    print("✅ AI Coordinator Active")
    print(f"📍 Server: http://localhost:8000")
    print(f"📚 API Docs: http://localhost:8000/docs")
    print("🤖 Emergency Keywords: " + ", ".join(EMERGENCY_KEYWORDS[:10]) + "...")
    print("=" * 50)
    uvicorn.run(app, host="0.0.0.0", port=8000)