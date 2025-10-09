#!/usr/bin/env python3
"""
Test the FastAPI endpoints
"""

import requests
import json
import time

API_URL = "http://localhost:8002"

def test_api():
    print("🧪 Testing FastAPI Summarization Service")
    print("=" * 50)
    
    # Test health check
    try:
        print("🔍 Testing health check...")
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed!")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    
    # Test summarization
    try:
        print("\n🔍 Testing summarization...")
        
        sample_text = """
        Artificial Intelligence (AI) has revolutionized numerous industries and continues to shape the future of technology. 
        Machine learning algorithms, a subset of AI, enable computers to learn and improve from experience without being 
        explicitly programmed. Deep learning, which uses neural networks with multiple layers, has achieved remarkable 
        success in image recognition, natural language processing, and speech recognition. The applications of AI span 
        across healthcare, finance, transportation, and entertainment. In healthcare, AI assists in medical diagnosis, 
        drug discovery, and personalized treatment plans. Financial institutions use AI for fraud detection, algorithmic 
        trading, and risk assessment. Autonomous vehicles rely on AI for navigation and decision-making.
        """
        
        payload = {
            "text": sample_text.strip(),
            "max_length": 150,
            "min_length": 50
        }
        
        start_time = time.time()
        response = requests.post(f"{API_URL}/summarize", json=payload, timeout=60)
        request_time = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Summarization successful!")
            print(f"   Input length: {data['input_length']} words")
            print(f"   Summary length: {data['summary_length']} words")
            print(f"   Compression ratio: {data['compression_ratio']}x")
            print(f"   Inference time: {data['inference_time']}s")
            print(f"   Total request time: {request_time:.3f}s")
            print(f"\n   Summary: {data['summary'][:200]}...")
            return True
        else:
            print(f"❌ Summarization failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Summarization error: {e}")
        return False

if __name__ == "__main__":
    success = test_api()
    if success:
        print("\n✅ All API tests passed!")
    else:
        print("\n❌ API tests failed!")
        print("Make sure the server is running: python app_simple.py")