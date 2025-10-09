from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import uvicorn
import os
from contextlib import asynccontextmanager

from app.api.routes import summarization
from app.core.config import settings
from app.models.summarizer import SummarizerModel
from app.database.mongodb import MongoDB

# Rate limiter
limiter = Limiter(key_func=get_remote_address)

# Global model instance
summarizer_model = None
db = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global summarizer_model, db
    print("🚀 Starting Semantic Document Summarizer...")
    
    # Initialize database
    db = MongoDB()
    await db.connect()
    
    # Initialize model
    summarizer_model = SummarizerModel()
    await summarizer_model.load_model()
    
    print("✅ Application startup complete!")
    yield
    
    # Shutdown
    print("🔄 Shutting down...")
    if db:
        await db.disconnect()
    print("✅ Shutdown complete!")

# Create FastAPI app
app = FastAPI(
    title="Semantic Document Summarizer",
    description="Production-grade abstractive summarization API using BART transformer",
    version="1.0.0",
    lifespan=lifespan
)

# Add rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(summarization.router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "message": "Semantic Document Summarizer API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "model_loaded": summarizer_model is not None,
        "database_connected": db is not None and db.client is not None
    }

# Dependency to get model instance
def get_summarizer():
    if summarizer_model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return summarizer_model

# Dependency to get database instance
def get_database():
    if db is None:
        raise HTTPException(status_code=503, detail="Database not connected")
    return db

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )