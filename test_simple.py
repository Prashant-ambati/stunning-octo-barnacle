#!/usr/bin/env python3
"""
Simple test script to verify the summarization model works
"""

import asyncio
from transformers import BartTokenizer, BartForConditionalGeneration
import torch
import time

async def test_summarization():
    print("🚀 Testing BART Summarization Model")
    print("=" * 50)
    
    # Sample text
    text = """
    Artificial Intelligence (AI) has revolutionized numerous industries and continues to shape the future of technology. 
    Machine learning algorithms, a subset of AI, enable computers to learn and improve from experience without being 
    explicitly programmed. Deep learning, which uses neural networks with multiple layers, has achieved remarkable 
    success in image recognition, natural language processing, and speech recognition. The applications of AI span 
    across healthcare, finance, transportation, and entertainment. In healthcare, AI assists in medical diagnosis, 
    drug discovery, and personalized treatment plans. Financial institutions use AI for fraud detection, algorithmic 
    trading, and risk assessment. Autonomous vehicles rely on AI for navigation and decision-making.
    """
    
    try:
        print("📥 Loading BART model...")
        tokenizer = BartTokenizer.from_pretrained("facebook/bart-large-cnn")
        model = BartForConditionalGeneration.from_pretrained("facebook/bart-large-cnn")
        
        print("✅ Model loaded successfully!")
        print(f"📊 Input text length: {len(text.split())} words")
        
        # Tokenize
        print("🔄 Generating summary...")
        start_time = time.time()
        
        inputs = tokenizer.encode(text, return_tensors="pt", max_length=1024, truncation=True)
        
        with torch.no_grad():
            summary_ids = model.generate(
                inputs,
                max_length=150,
                min_length=50,
                num_beams=4,
                length_penalty=2.0,
                early_stopping=True
            )
        
        summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
        inference_time = time.time() - start_time
        
        print("✅ Summary generated!")
        print(f"⏱️ Inference time: {inference_time:.3f}s")
        print(f"📊 Summary length: {len(summary.split())} words")
        print(f"📈 Compression ratio: {len(text.split()) / len(summary.split()):.2f}x")
        
        print("\n📝 Original Text (first 200 chars):")
        print(f"{text[:200]}...")
        
        print("\n📄 Generated Summary:")
        print(f"{summary}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_summarization())
    if success:
        print("\n✅ Basic summarization test passed!")
    else:
        print("\n❌ Test failed!")