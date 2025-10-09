#!/usr/bin/env python3
"""
Cloud-optimized FastAPI app for deployment on Railway/Render/Heroku
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import BartTokenizer, BartForConditionalGeneration
import torch
import time
import os
from typing import Optional
from datetime import datetime
import uvicorn

# Global model variables
tokenizer = None
model = None
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Pydantic models
class SummarizationRequest(BaseModel):
    text: str = Field(..., min_length=50, max_length=10000, description="Text to summarize")
    max_length: Optional[int] = Field(150, ge=50, le=500, description="Maximum summary length")
    min_length: Optional[int] = Field(50, ge=10, le=200, description="Minimum summary length")

class SummarizationResponse(BaseModel):
    summary: str
    inference_time: float
    input_length: int
    summary_length: int
    compression_ratio: float
    timestamp: datetime

# Create FastAPI app
app = FastAPI(
    title="Semantic Document Summarizer API",
    description="BART-based abstractive text summarization API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Load model on startup"""
    global tokenizer, model
    print("🚀 Loading BART model...")
    
    try:
        # Use smaller model for cloud deployment if memory is limited
        model_name = os.getenv("MODEL_NAME", "facebook/bart-large-cnn")
        
        tokenizer = BartTokenizer.from_pretrained(model_name)
        model = BartForConditionalGeneration.from_pretrained(model_name).to(device)
        
        print(f"✅ Model {model_name} loaded successfully on {device}!")
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        # Don't raise in production to allow health checks
        pass

@app.get("/")
async def root():
    return {
        "message": "Semantic Document Summarizer API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "device": str(device),
        "model_name": os.getenv("MODEL_NAME", "facebook/bart-large-cnn")
    }

@app.post("/summarize", response_model=SummarizationResponse)
async def summarize_text(request: SummarizationRequest):
    """Summarize a text document"""
    if model is None or tokenizer is None:
        raise HTTPException(
            status_code=503, 
            detail="Model not loaded. Please wait for model initialization or check server logs."
        )
    
    try:
        start_time = time.time()
        
        # Tokenize input
        inputs = tokenizer.encode(
            request.text,
            return_tensors="pt",
            max_length=1024,
            truncation=True
        ).to(device)
        
        # Generate summary with optimized parameters for cloud deployment
        with torch.no_grad():
            summary_ids = model.generate(
                inputs,
                max_length=request.max_length,
                min_length=request.min_length,
                num_beams=2,  # Reduced for faster inference
                length_penalty=2.0,
                early_stopping=True,
                do_sample=False  # Deterministic output
            )
        
        # Decode summary
        summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
        inference_time = time.time() - start_time
        
        # Calculate metrics
        input_words = len(request.text.split())
        summary_words = len(summary.split())
        compression_ratio = input_words / summary_words if summary_words > 0 else 0
        
        return SummarizationResponse(
            summary=summary,
            inference_time=round(inference_time, 3),
            input_length=input_words,
            summary_length=summary_words,
            compression_ratio=round(compression_ratio, 2),
            timestamp=datetime.utcnow()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")

@app.get("/model-info")
async def get_model_info():
    """Get model information"""
    return {
        "model_name": os.getenv("MODEL_NAME", "facebook/bart-large-cnn"),
        "model_type": "PyTorch",
        "device": str(device),
        "model_loaded": model is not None,
        "memory_optimized": True
    }

# For cloud deployment
if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        "api_cloud:app",
        host="0.0.0.0",
        port=port,
        reload=False
    )