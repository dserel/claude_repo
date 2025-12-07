"""
Main FastAPI application
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from .api import games, events, reels, stats
from .core.database import init_db

# Create FastAPI app
app = FastAPI(
    title="Basketball Video Analysis API",
    description="API for analyzing basketball game videos, tagging events, and generating highlight reels",
    version="1.0.0",
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(games.router)
app.include_router(events.router)
app.include_router(reels.router)
app.include_router(stats.router)

# Mount static file directories for serving videos and reels
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs/reels", exist_ok=True)
os.makedirs("outputs/thumbnails", exist_ok=True)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/reels", StaticFiles(directory="outputs/reels"), name="reels")
app.mount("/thumbnails", StaticFiles(directory="outputs/thumbnails"), name="thumbnails")


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()
    print("✅ Database initialized")
    print("✅ Basketball Video Analysis API is running")
    print("📚 API docs available at: http://localhost:8000/docs")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Basketball Video Analysis API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "games": "/games",
            "events": "/events",
            "reels": "/reels",
            "stats": "/stats"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "basketball-analysis-api"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
