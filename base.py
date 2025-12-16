import json
import os
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

app = FastAPI()

# --- Configuration ---
DB_FILE = "submissions.json"

# --- CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Middleware for Request Logging ---
@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"\n{'='*50}")
    print(f"Incoming Request:")
    print(f"Method: {request.method}")
    print(f"URL: {request.url}")
    print(f"Headers: {dict(request.headers)}")
    print(f"Client: {request.client}")
    print(f"{'='*50}\n")
    
    response = await call_next(request)
    return response

# --- Data Models ---
class UserSubmission(BaseModel):
    name: str
    phone: str

# --- Helper Functions ---
def load_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, 'w') as f:
            json.dump([], f)
    try:
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []

def save_db(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# --- Endpoints ---
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "message": "FastAPI server is running!",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Another health check endpoint"""
    return {"status": "healthy"}

@app.post("/submit")
async def submit_details(submission: UserSubmission):
    """Receives user details and appends them to the JSON file."""
    print(f"\n📥 Received submission: {submission}")
    
    if not submission.name or not submission.phone:
        raise HTTPException(status_code=400, detail="Name and Phone are required")
    
    # Load existing data
    data = load_db()
    
    # Add timestamp
    entry = submission.dict()
    entry['timestamp'] = datetime.now().isoformat()
    entry['id'] = len(data) + 1
    
    # Append new entry
    data.append(entry)
    
    # Save back to file
    save_db(data)
    
    print(f"✅ Saved successfully! Total entries: {len(data)}")
    
    return {
        "status": "success",
        "message": "Details saved successfully",
        "data": entry
    }

@app.get("/view-submissions")
async def view_submissions():
    """Returns all stored submissions."""
    data = load_db()
    print(f"📊 Returning {len(data)} submissions")
    return {"count": len(data), "submissions": data}

@app.options("/submit")
async def options_submit():
    """Handle preflight OPTIONS request"""
    return {"status": "ok"}

if __name__ == "__main__":
    print("🚀 Starting FastAPI server...")
    print("📝 Make sure to:")
    print("   1. Run: ngrok http 8000")
    print("   2. Use the ngrok HTTPS URL in your frontend")
    print("   3. Check this terminal for incoming requests")
    print("\n" + "="*50 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
