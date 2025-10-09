import torch
from transformers import BartTokenizer, BartForConditionalGeneration
import onnxruntime as ort
from optimum.onnxruntime import ORTModelForSeq2SeqLM
import os
import time
from typing import List, Dict, Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

class SummarizerModel:
    def __init__(self):
        self.tokenizer = None
        self.model = None
        self.onnx_model = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model_loaded = False
        
    async def load_model(self):
        """Load the BART model and tokenizer"""
        try:
            logger.info(f"Loading model: {settings.MODEL_NAME}")
            
            # Load tokenizer
            self.tokenizer = BartTokenizer.from_pretrained(settings.MODEL_NAME)
            
            if settings.USE_ONNX and os.path.exists(f"{settings.MODEL_PATH}onnx/"):
                # Load ONNX optimized model
                logger.info("Loading ONNX optimized model...")
                self.onnx_model = ORTModelForSeq2SeqLM.from_pretrained(
                    f"{settings.MODEL_PATH}onnx/",
                    provider="CPUExecutionProvider"
                )
            else:
                # Load PyTorch model
                logger.info("Loading PyTorch model...")
                self.model = BartForConditionalGeneration.from_pretrained(
                    settings.MODEL_NAME
                ).to(self.device)
                
                # Convert to ONNX for optimization if directory doesn't exist
                if settings.USE_ONNX:
                    await self._convert_to_onnx()
            
            self.model_loaded = True
            logger.info("✅ Model loaded successfully!")
            
        except Exception as e:
            logger.error(f"❌ Error loading model: {str(e)}")
            raise
    
    async def _convert_to_onnx(self):
        """Convert PyTorch model to ONNX format for optimization"""
        try:
            logger.info("Converting model to ONNX format...")
            os.makedirs(f"{settings.MODEL_PATH}onnx/", exist_ok=True)
            
            # Convert using optimum
            from optimum.onnxruntime import ORTModelForSeq2SeqLM
            
            onnx_model = ORTModelForSeq2SeqLM.from_pretrained(
                settings.MODEL_NAME,
                export=True
            )
            onnx_model.save_pretrained(f"{settings.MODEL_PATH}onnx/")
            
            # Load the converted model
            self.onnx_model = onnx_model
            self.model = None  # Free PyTorch model memory
            
            logger.info("✅ Model converted to ONNX successfully!")
            
        except Exception as e:
            logger.warning(f"⚠️ ONNX conversion failed: {str(e)}. Using PyTorch model.")
    
    async def summarize(
        self,
        text: str,
        max_length: Optional[int] = None,
        min_length: Optional[int] = None,
        num_beams: int = 4,
        length_penalty: float = 2.0,
        early_stopping: bool = True
    ) -> Dict[str, any]:
        """Generate summary for input text"""
        if not self.model_loaded:
            raise RuntimeError("Model not loaded")
        
        start_time = time.time()
        
        # Set default lengths
        max_length = max_length or settings.MAX_LENGTH
        min_length = min_length or settings.MIN_LENGTH
        
        try:
            # Tokenize input
            inputs = self.tokenizer.encode(
                text,
                return_tensors="pt",
                max_length=1024,
                truncation=True
            )
            
            # Generate summary
            if self.onnx_model:
                # Use ONNX model
                summary_ids = self.onnx_model.generate(
                    inputs,
                    max_length=max_length,
                    min_length=min_length,
                    num_beams=num_beams,
                    length_penalty=length_penalty,
                    early_stopping=early_stopping
                )
            else:
                # Use PyTorch model
                inputs = inputs.to(self.device)
                with torch.no_grad():
                    summary_ids = self.model.generate(
                        inputs,
                        max_length=max_length,
                        min_length=min_length,
                        num_beams=num_beams,
                        length_penalty=length_penalty,
                        early_stopping=early_stopping
                    )
            
            # Decode summary
            summary = self.tokenizer.decode(
                summary_ids[0],
                skip_special_tokens=True
            )
            
            inference_time = time.time() - start_time
            
            return {
                "summary": summary,
                "inference_time": round(inference_time, 3),
                "input_length": len(text.split()),
                "summary_length": len(summary.split()),
                "compression_ratio": round(len(text.split()) / len(summary.split()), 2)
            }
            
        except Exception as e:
            logger.error(f"❌ Summarization error: {str(e)}")
            raise
    
    async def batch_summarize(self, texts: List[str], **kwargs) -> List[Dict[str, any]]:
        """Summarize multiple texts"""
        results = []
        for text in texts:
            result = await self.summarize(text, **kwargs)
            results.append(result)
        return results
    
    def get_model_info(self) -> Dict[str, any]:
        """Get model information"""
        return {
            "model_name": settings.MODEL_NAME,
            "model_type": "ONNX" if self.onnx_model else "PyTorch",
            "device": str(self.device),
            "model_loaded": self.model_loaded,
            "max_length": settings.MAX_LENGTH,
            "min_length": settings.MIN_LENGTH
        }