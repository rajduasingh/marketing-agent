import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.api.endpoints import router as api_router
from app.db.init_db import init_db

app = FastAPI(
    title="Bayer Agri I2V AI Video Platform",
    description="Controlled AI co-creation marketing agent platform for Bayer Agri Input Products",
    version="1.0.0"
)

# Enable CORS for local testing & web frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def startup_db_client():
    try:
        init_db()
    except Exception as e:
        print(f"[Main] Warning initializing DB on startup: {e}")

# Include API Endpoints
app.include_router(api_router, prefix="/api")

# Static & Output File Serving
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
OUTPUTS_DIR = os.path.join(os.path.dirname(BASE_DIR), "outputs")

os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(OUTPUTS_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/outputs", StaticFiles(directory=OUTPUTS_DIR), name="outputs")

@app.get("/")
def read_root():
    index_file = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Welcome to Bayer Agri I2V AI Video Marketing Platform API"}
