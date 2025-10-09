#!/usr/bin/env python3
"""
Demo script to test the summarization API
"""

import requests
import json
import time
from typing import List

# API Configuration
API_BASE_URL = "http://localhost:8000"

# Sample texts for testing
SAMPLE_TEXTS = [
    """
    Artificial Intelligence (AI) has revolutionized numerous industries and continues to shape the future of technology. 
    Machine learning algorithms, a subset of AI, enable computers to learn and improve from experience without being 
    explicitly programmed. Deep learning, which uses neural networks with multiple layers, has achieved remarkable 
    success in image recognition, natural language processing, and speech recognition. The applications of AI span 
    across healthcare, finance, transportation, and entertainment. In healthcare, AI assists in medical diagnosis, 
    drug discovery, and personalized treatment plans. Financial institutions use AI for fraud detection, algorithmic 
    trading, and risk assessment. Autonomous vehicles rely on AI for navigation and decision-making. However, the 
    rapid advancement of AI also raises ethical concerns about job displacement, privacy, and the need for responsible 
    AI development. As we move forward, it's crucial to balance innovation with ethical considerations to ensure AI 
    benefits humanity as a whole.
    """,
    
    """
    Climate change represents one of the most pressing challenges of our time, with far-reaching consequences for 
    ecosystems, human societies, and the global economy. Rising global temperatures, primarily caused by greenhouse 
    gas emissions from human activities, have led to melting ice caps, rising sea levels, and extreme weather events. 
    The Paris Agreement, signed by nearly 200 countries, aims to limit global warming to well below 2 degrees Celsius 
    above pre-industrial levels. Renewable energy sources such as solar, wind, and hydroelectric power are becoming 
    increasingly cost-effective and widespread. Many countries have committed to achieving net-zero carbon emissions 
    by 2050. However, the transition to clean energy requires significant investment in infrastructure, technology, 
    and policy changes. Individual actions, such as reducing energy consumption, using public transportation, and 
    supporting sustainable practices, also play a crucial role in addressing climate change. The urgency of this 
    issue demands immediate and coordinated global action to mitigate its impacts and adapt to changing conditions.
    """,
    
    """
    The COVID-19 pandemic has fundamentally transformed the way we work, learn, and interact with one another. 
    Remote work, once considered a luxury or exception, became the norm for millions of employees worldwide. 
    Video conferencing platforms experienced unprecedented growth as businesses adapted to virtual meetings and 
    collaboration. Educational institutions rapidly shifted to online learning, highlighting both the potential 
    and limitations of digital education. The pandemic accelerated digital transformation across industries, 
    with e-commerce, telemedicine, and digital payments seeing significant adoption. Supply chains were disrupted, 
    leading to shortages and delays in various sectors. Healthcare systems were overwhelmed, emphasizing the 
    importance of pandemic preparedness and public health infrastructure. The development and distribution of 
    vaccines in record time showcased the power of scientific collaboration and innovation. As we emerge from 
    the pandemic, many of these changes are likely to persist, reshaping the future of work and society.
    """
]

class APIDemoClient:
    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
    
    def check_health(self):
        """Check if the API is healthy"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            if response.status_code == 200:
                data = response.json()
                print("✅ API Health Check:")
                print(f"   Status: {data.get('status', 'unknown')}")
                print(f"   Model Loaded: {data.get('model_loaded', False)}")
                print(f"   Database Connected: {data.get('database_connected', False)}")
                return True
            else:
                print(f"❌ Health check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Health check error: {e}")
            return False
    
    def get_model_info(self):
        """Get model information"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/summarize/model-info")
            if response.status_code == 200:
                data = response.json()
                print("\n📊 Model Information:")
                print(f"   Model: {data.get('model_name', 'unknown')}")
                print(f"   Type: {data.get('model_type', 'unknown')}")
                print(f"   Device: {data.get('device', 'unknown')}")
                print(f"   Max Length: {data.get('max_length', 'unknown')}")
                return data
            else:
                print(f"❌ Failed to get model info: {response.status_code}")
                return None
        except Exception as e:
            print(f"❌ Model info error: {e}")
            return None
    
    def summarize_text(self, text: str, max_length: int = 150, min_length: int = 50):
        """Summarize a single text"""
        try:
            payload = {
                "text": text,
                "max_length": max_length,
                "min_length": min_length,
                "save_to_db": True
            }
            
            start_time = time.time()
            response = self.session.post(
                f"{self.base_url}/api/v1/summarize/",
                json=payload
            )
            request_time = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                print(f"\n📝 Summary Generated:")
                print(f"   Input Length: {data.get('input_length', 0)} words")
                print(f"   Summary Length: {data.get('summary_length', 0)} words")
                print(f"   Compression Ratio: {data.get('compression_ratio', 0):.2f}x")
                print(f"   Inference Time: {data.get('inference_time', 0):.3f}s")
                print(f"   Total Request Time: {request_time:.3f}s")
                print(f"\n   Original Text (first 100 chars):")
                print(f"   {text[:100]}...")
                print(f"\n   Summary:")
                print(f"   {data.get('summary', 'No summary generated')}")
                return data
            else:
                print(f"❌ Summarization failed: {response.status_code}")
                print(f"   Error: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Summarization error: {e}")
            return None
    
    def batch_summarize(self, texts: List[str], max_length: int = 150):
        """Summarize multiple texts"""
        try:
            payload = {
                "texts": texts,
                "max_length": max_length,
                "save_to_db": True
            }
            
            start_time = time.time()
            response = self.session.post(
                f"{self.base_url}/api/v1/summarize/batch",
                json=payload
            )
            request_time = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                print(f"\n📚 Batch Summarization Results:")
                print(f"   Batch Size: {data.get('batch_size', 0)}")
                print(f"   Total Time: {data.get('total_time', 0):.3f}s")
                print(f"   Request Time: {request_time:.3f}s")
                print(f"   Avg Time per Summary: {data.get('total_time', 0) / data.get('batch_size', 1):.3f}s")
                
                summaries = data.get('summaries', [])
                for i, summary in enumerate(summaries):
                    print(f"\n   Summary {i+1}:")
                    print(f"     Compression: {summary.get('compression_ratio', 0):.2f}x")
                    print(f"     Text: {summary.get('summary', 'No summary')[:100]}...")
                
                return data
            else:
                print(f"❌ Batch summarization failed: {response.status_code}")
                print(f"   Error: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Batch summarization error: {e}")
            return None
    
    def get_stats(self):
        """Get API statistics"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/summarize/stats")
            if response.status_code == 200:
                data = response.json()
                print(f"\n📈 API Statistics:")
                print(f"   Total Summaries: {data.get('total_summaries', 0)}")
                print(f"   Recent (24h): {data.get('recent_summaries_24h', 0)}")
                
                averages = data.get('averages', {})
                print(f"   Avg Inference Time: {averages.get('avg_inference_time', 0):.3f}s")
                print(f"   Avg Compression Ratio: {averages.get('avg_compression_ratio', 0):.2f}x")
                print(f"   Avg Input Length: {averages.get('avg_input_length', 0):.0f} words")
                print(f"   Avg Summary Length: {averages.get('avg_summary_length', 0):.0f} words")
                
                return data
            else:
                print(f"❌ Failed to get stats: {response.status_code}")
                return None
        except Exception as e:
            print(f"❌ Stats error: {e}")
            return None

def main():
    print("🚀 Semantic Document Summarizer - API Demo")
    print("=" * 50)
    
    # Initialize client
    client = APIDemoClient()
    
    # Check health
    if not client.check_health():
        print("\n❌ API is not healthy. Please start the service first.")
        print("Run: python -m app.main")
        return
    
    # Get model info
    client.get_model_info()
    
    # Test single summarization
    print("\n" + "=" * 50)
    print("🔍 Testing Single Text Summarization")
    print("=" * 50)
    
    result = client.summarize_text(SAMPLE_TEXTS[0])
    
    # Test batch summarization
    print("\n" + "=" * 50)
    print("🔍 Testing Batch Summarization")
    print("=" * 50)
    
    batch_result = client.batch_summarize(SAMPLE_TEXTS[:2])
    
    # Get statistics
    print("\n" + "=" * 50)
    print("📊 API Statistics")
    print("=" * 50)
    
    client.get_stats()
    
    print("\n✅ Demo completed successfully!")
    print("\nTo explore more:")
    print(f"  - API Docs: {API_BASE_URL}/docs")
    print(f"  - Health Check: {API_BASE_URL}/health")
    print(f"  - Model Info: {API_BASE_URL}/api/v1/summarize/model-info")

if __name__ == "__main__":
    main()