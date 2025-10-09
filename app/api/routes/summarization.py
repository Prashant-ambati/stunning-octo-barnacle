from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from slowapi import Limiter
from slowapi.util import get_remote_address
from pydantic import BaseModel, Field
from typing import List, Optional
import time
from datetime import datetime

from app.models.summarizer import SummarizerModel
from app.database.mongodb import MongoDB
from app.core.config import settings

router = APIRouter(prefix="/summarize", tags=["summarization"])
limiter = Limiter(key_func=get_remote_address)

# Pydantic models
class SummarizationRequest(BaseModel):
    text: str = Field(..., min_length=50, max_length=10000, description="Text to summarize")
    max_length: Optional[int] = Field(None, ge=50, le=500, description="Maximum summary length")
    min_length: Optional[int] = Field(None, ge=10, le=200, description="Minimum summary length")
    num_beams: Optional[int] = Field(4, ge=1, le=10, description="Number of beams for beam search")
    length_penalty: Optional[float] = Field(2.0, ge=0.5, le=3.0, description="Length penalty")
    save_to_db: Optional[bool] = Field(True, description="Save summary to database")

class BatchSummarizationRequest(BaseModel):
    texts: List[str] = Field(..., min_items=1, max_items=10, description="List of texts to summarize")
    max_length: Optional[int] = Field(None, ge=50, le=500)
    min_length: Optional[int] = Field(None, ge=10, le=200)
    num_beams: Optional[int] = Field(4, ge=1, le=10)
    length_penalty: Optional[float] = Field(2.0, ge=0.5, le=3.0)
    save_to_db: Optional[bool] = Field(True)

class SummarizationResponse(BaseModel):
    summary: str
    inference_time: float
    input_length: int
    summary_length: int
    compression_ratio: float
    timestamp: datetime
    summary_id: Optional[str] = None

class BatchSummarizationResponse(BaseModel):
    summaries: List[SummarizationResponse]
    total_time: float
    batch_size: int

# Dependency injection
def get_summarizer():
    from app.main import summarizer_model
    if summarizer_model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return summarizer_model

def get_database():
    from app.main import db
    if db is None:
        raise HTTPException(status_code=503, detail="Database not connected")
    return db

async def save_summary_to_db(
    db: MongoDB,
    text: str,
    summary: str,
    metadata: dict
):
    """Background task to save summary to database"""
    try:
        await db.save_summary(text, summary, metadata)
    except Exception as e:
        print(f"Failed to save to database: {e}")

@router.post("/", response_model=SummarizationResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def summarize_text(
    request: SummarizationRequest,
    background_tasks: BackgroundTasks,
    summarizer: SummarizerModel = Depends(get_summarizer),
    db: MongoDB = Depends(get_database)
):
    """Summarize a single text document"""
    try:
        # Generate summary
        result = await summarizer.summarize(
            text=request.text,
            max_length=request.max_length,
            min_length=request.min_length,
            num_beams=request.num_beams,
            length_penalty=request.length_penalty
        )
        
        # Prepare response
        response = SummarizationResponse(
            summary=result["summary"],
            inference_time=result["inference_time"],
            input_length=result["input_length"],
            summary_length=result["summary_length"],
            compression_ratio=result["compression_ratio"],
            timestamp=datetime.utcnow()
        )
        
        # Save to database in background
        if request.save_to_db:
            background_tasks.add_task(
                save_summary_to_db,
                db,
                request.text,
                result["summary"],
                {
                    "inference_time": result["inference_time"],
                    "input_length": result["input_length"],
                    "summary_length": result["summary_length"],
                    "compression_ratio": result["compression_ratio"],
                    "parameters": {
                        "max_length": request.max_length,
                        "min_length": request.min_length,
                        "num_beams": request.num_beams,
                        "length_penalty": request.length_penalty
                    }
                }
            )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")

@router.post("/batch", response_model=BatchSummarizationResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE//2}/minute")
async def summarize_batch(
    request: BatchSummarizationRequest,
    background_tasks: BackgroundTasks,
    summarizer: SummarizerModel = Depends(get_summarizer),
    db: MongoDB = Depends(get_database)
):
    """Summarize multiple text documents"""
    try:
        start_time = time.time()
        
        # Generate summaries
        results = await summarizer.batch_summarize(
            texts=request.texts,
            max_length=request.max_length,
            min_length=request.min_length,
            num_beams=request.num_beams,
            length_penalty=request.length_penalty
        )
        
        total_time = time.time() - start_time
        
        # Prepare responses
        summaries = []
        for i, result in enumerate(results):
            summary_response = SummarizationResponse(
                summary=result["summary"],
                inference_time=result["inference_time"],
                input_length=result["input_length"],
                summary_length=result["summary_length"],
                compression_ratio=result["compression_ratio"],
                timestamp=datetime.utcnow()
            )
            summaries.append(summary_response)
            
            # Save to database in background
            if request.save_to_db:
                background_tasks.add_task(
                    save_summary_to_db,
                    db,
                    request.texts[i],
                    result["summary"],
                    {
                        "inference_time": result["inference_time"],
                        "input_length": result["input_length"],
                        "summary_length": result["summary_length"],
                        "compression_ratio": result["compression_ratio"],
                        "batch_index": i,
                        "batch_size": len(request.texts)
                    }
                )
        
        return BatchSummarizationResponse(
            summaries=summaries,
            total_time=round(total_time, 3),
            batch_size=len(request.texts)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch summarization failed: {str(e)}")

@router.get("/model-info")
async def get_model_info(summarizer: SummarizerModel = Depends(get_summarizer)):
    """Get information about the loaded model"""
    return summarizer.get_model_info()

@router.get("/stats")
async def get_stats(db: MongoDB = Depends(get_database)):
    """Get summarization statistics"""
    try:
        stats = await db.get_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")

@router.get("/history")
async def get_history(
    limit: int = 10,
    skip: int = 0,
    db: MongoDB = Depends(get_database)
):
    """Get summarization history"""
    try:
        history = await db.get_history(limit=limit, skip=skip)
        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get history: {str(e)}")