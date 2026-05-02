from fastapi import FastAPI, File, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import socketio
import uvicorn
from datetime import datetime
import json
import os
from typing import List, Optional
import base64
from io import BytesIO
from PIL import Image
import aiohttp
import asyncio

# MongoDB
from pymongo import MongoClient
from bson import ObjectId

from config import API_HOST, API_PORT, CORS_ORIGINS, MONGO_URI, DB_NAME, UPLOAD_DIR, MAX_BATCH_SIZE

app = FastAPI(title="Shader AI App", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Socket.IO
sio = socketio.AsyncServer(cors_allowed_origins="*", async_mode="asgi")
socket_app = socketio.ASGIApp(sio, app)

# MongoDB connection
client = MongoClient(MONGO_URI)
db = client[DB_NAME]
shaders_collection = db.shaders
images_collection = db.images

# Ensure upload directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ============================================================
# MODELS
# ============================================================

class ShaderModel:
    def __init__(self, name: str, code: str, category: str, tags: List[str], 
                 description: str = "", preview_url: str = "", created_by: str = "system"):
        self.name = name
        self.code = code
        self.category = category
        self.tags = tags
        self.description = description
        self.preview_url = preview_url
        self.created_by = created_by
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.likes = 0
        self.views = 0

# ============================================================
# REST API ENDPOINTS
# ============================================================

@app.get("/")
async def root():
    return {"message": "Shader AI App API", "version": "1.0.0"}

@app.get("/api/shaders")
async def get_shaders(category: Optional[str] = None, tag: Optional[str] = None, limit: int = 50):
    query = {}
    if category:
        query["category"] = category
    if tag:
        query["tags"] = {"$in": [tag]}
    
    shaders = list(shaders_collection.find(query).limit(limit))
    for shader in shaders:
        shader["_id"] = str(shader["_id"])
    return shaders

@app.get("/api/shaders/{shader_id}")
async def get_shader(shader_id: str):
    shader = shaders_collection.find_one({"_id": ObjectId(shader_id)})
    if not shader:
        return JSONResponse(status_code=404, content={"error": "Shader not found"})
    shader["_id"] = str(shader["_id"])
    shaders_collection.update_one({"_id": ObjectId(shader_id)}, {"$inc": {"views": 1}})
    return shader

@app.post("/api/shaders")
async def create_shader(shader_data: dict):
    shader = {
        **shader_data,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "likes": 0,
        "views": 0
    }
    result = shaders_collection.insert_one(shader)
    shader["_id"] = str(result.inserted_id)
    
    # Notify all clients
    await sio.emit("shader_created", shader)
    return shader

@app.put("/api/shaders/{shader_id}")
async def update_shader(shader_id: str, shader_data: dict):
    shader_data["updated_at"] = datetime.now()
    shaders_collection.update_one({"_id": ObjectId(shader_id)}, {"$set": shader_data})
    shader = shaders_collection.find_one({"_id": ObjectId(shader_id)})
    shader["_id"] = str(shader["_id"])
    await sio.emit("shader_updated", shader)
    return shader

@app.delete("/api/shaders/{shader_id}")
async def delete_shader(shader_id: str):
    shaders_collection.delete_one({"_id": ObjectId(shader_id)})
    await sio.emit("shader_deleted", {"id": shader_id})
    return {"message": "Shader deleted"}

@app.post("/api/shaders/{shader_id}/like")
async def like_shader(shader_id: str):
    shaders_collection.update_one({"_id": ObjectId(shader_id)}, {"$inc": {"likes": 1}})
    shader = shaders_collection.find_one({"_id": ObjectId(shader_id)})
    await sio.emit("shader_liked", {"id": shader_id, "likes": shader["likes"]})
    return {"likes": shader["likes"]}

# ============================================================
# IMAGE UPLOAD & ANALYSIS
# ============================================================

@app.post("/api/upload")
async def upload_image(file: UploadFile = File(...)):
    contents = await file.read()
    
    # Save image
    image_id = str(ObjectId())
    image_path = f"{UPLOAD_DIR}/{image_id}.png"
    
    with open(image_path, "wb") as f:
        f.write(contents)
    
    # Store in DB
    image_doc = {
        "_id": image_id,
        "filename": file.filename,
        "path": image_path,
        "uploaded_at": datetime.now(),
        "analysis": None
    }
    images_collection.insert_one(image_doc)
    
    return {"image_id": image_id, "path": image_path}

@app.post("/api/analyze-image/{image_id}")
async def analyze_image(image_id: str):
    image_doc = images_collection.find_one({"_id": image_id})
    if not image_doc:
        return JSONResponse(status_code=404, content={"error": "Image not found"})
    
    # Read image and convert to base64
    with open(image_doc["path"], "rb") as f:
        image_base64 = base64.b64encode(f.read()).decode()
    
    # Analyze with AI (placeholder - integrate with your preferred AI service)
    analysis = await analyze_with_ai(image_base64)
    
    images_collection.update_one(
        {"_id": image_id},
        {"$set": {"analysis": analysis, "analyzed_at": datetime.now()}}
    )
    
    # Generate shader from analysis
    shader_code = generate_shader_from_analysis(analysis)
    
    return {
        "image_id": image_id,
        "analysis": analysis,
        "generated_shader": shader_code
    }

async def analyze_with_ai(image_base64: str) -> dict:
    """Analyze image using AI service"""
    # Placeholder - integrate with OpenAI, Claude, or other vision API
    return {
        "colors": ["#FF6B6B", "#4ECDC4", "#45B7D1"],
        "patterns": ["geometric", "gradient"],
        "mood": "energetic",
        "complexity": "medium",
        "description": "Vibrant geometric pattern with smooth gradients"
    }

def generate_shader_from_analysis(analysis: dict) -> str:
    """Generate GLSL shader based on image analysis"""
    colors = analysis.get("colors", ["#FF6B6B", "#4ECDC4"])
    
    # Convert hex to vec3
    def hex_to_vec3(hex_color):
        hex_color = hex_color.lstrip('#')
        r = int(hex_color[0:2], 16) / 255.0
        g = int(hex_color[2:4], 16) / 255.0
        b = int(hex_color[4:6], 16) / 255.0
        return f"vec3({r:.3f}, {g:.3f}, {b:.3f})"
    
    color_vars = ", ".join([hex_to_vec3(c) for c in colors[:3]])
    
    shader = f"""
// Auto-generated from image analysis
// Colors: {', '.join(colors)}
// Mood: {analysis.get('mood', 'neutral')}

precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

vec3 palette(float t, vec3 a, vec3 b, vec3 c, vec3 d) {{
    return a + b * cos(6.28318 * (c * t + d));
}}

void main() {{
    vec2 uv = gl_FragCoord.xy / u_resolution;
    vec2 center = uv - 0.5;
    float dist = length(center);
    float angle = atan(center.y, center.x);
    
    float t = u_time * 0.5;
    
    vec3 col = palette(
        dist + t * 0.1,
        vec3(0.5, 0.5, 0.5),
        vec3(0.5, 0.5, 0.5),
        vec3(1.0, 1.0, 1.0),
        vec3({color_vars})
    );
    
    col *= 1.0 - dist * 0.5;
    col += 0.1 * sin(angle * 3.0 + t);
    
    gl_FragColor = vec4(col, 1.0);
}}
"""
    return shader

# ============================================================
# BULK SHADER GENERATION
# ============================================================

@app.post("/api/generate-shaders")
async def generate_shaders_batch(config: dict):
    count = min(config.get("count", 10), MAX_BATCH_SIZE)
    category = config.get("category", "generated")
    
    generated = []
    for i in range(count):
        shader = generate_shader(i, category)
        result = shaders_collection.insert_one(shader)
        shader["_id"] = str(result.inserted_id)
        generated.append(shader)
    
    await sio.emit("shaders_batch_generated", {"count": len(generated)})
    return {"generated": len(generated), "shaders": generated}

from shader_generator import generate_shader

# ============================================================
# WEBSOCKET EVENTS
# ============================================================

@sio.event
async def connect(sid, environ):
    print(f"Client connected: {sid}")
    connected_clients[sid] = {"connected_at": datetime.now()}
    await sio.emit("connected", {"sid": sid}, room=sid)

@sio.event
async def disconnect(sid):
    print(f"Client disconnected: {sid}")
    if sid in connected_clients:
        del connected_clients[sid]

@sio.event
async def join_room(sid, room_name):
    await sio.enter_room(sid, room_name)
    await sio.emit("room_joined", {"room": room_name}, room=sid)

@sio.event
async def leave_room(sid, room_name):
    await sio.leave_room(sid, room_name)
    await sio.emit("room_left", {"room": room_name}, room=sid)

@sio.event
async def shader_preview(sid, data):
    # Broadcast shader preview to all clients in room
    await sio.emit("shader_preview_update", data, skip_sid=sid)

@sio.event
async def cursor_move(sid, data):
    # Real-time cursor tracking
    data["sid"] = sid
    await sio.emit("cursor_update", data, skip_sid=sid)

@sio.event
async def chat_message(sid, data):
    # Chat between users
    data["timestamp"] = datetime.now().isoformat()
    await sio.emit("chat_message", data)

# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    uvicorn.run(socket_app, host=API_HOST, port=API_PORT)
