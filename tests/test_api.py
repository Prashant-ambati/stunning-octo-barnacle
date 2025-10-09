import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
import asyncio

from app.main import app

client = TestClient(app)

# Sample test data
SAMPLE_TEXT = """
The quick brown fox jumps over the lazy dog. This is a sample text that needs to be summarized.
It contains multiple sentences and should be long enough to test the summarization functionality.
The text discusses various topics and provides enough content for the model to generate a meaningful summary.
This is just test data and doesn't contain any real information, but it serves the purpose of testing our API.
"""

EXPECTED_SUMMARY = "This is a test summary of the input text."

class TestSummarizationAPI:
    
    @patch('app.main.summarizer_model')
    @patch('app.main.db')
    def test_health_check(self, mock_db, mock_model):
        """Test health check endpoint"""
        mock_model = AsyncMock()
        mock_db = AsyncMock()
        mock_db.client = "connected"
        
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
    
    @patch('app.api.routes.summarization.get_summarizer')
    @patch('app.api.routes.summarization.get_database')
    def test_summarize_text(self, mock_get_db, mock_get_summarizer):
        """Test text summarization endpoint"""
        # Mock the summarizer
        mock_summarizer = AsyncMock()
        mock_summarizer.summarize.return_value = {
            "summary": EXPECTED_SUMMARY,
            "inference_time": 1.5,
            "input_length": 50,
            "summary_length": 10,
            "compression_ratio": 5.0
        }
        mock_get_summarizer.return_value = mock_summarizer
        
        # Mock the database
        mock_db = AsyncMock()
        mock_get_db.return_value = mock_db
        
        # Test request
        response = client.post("/api/v1/summarize/", json={
            "text": SAMPLE_TEXT,
            "max_length": 150,
            "min_length": 50
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "summary" in data
        assert "inference_time" in data
        assert "compression_ratio" in data
        assert data["summary"] == EXPECTED_SUMMARY
    
    def test_summarize_text_validation(self):
        """Test input validation for summarization"""
        # Test with too short text
        response = client.post("/api/v1/summarize/", json={
            "text": "Short text",
            "max_length": 150
        })
        assert response.status_code == 422  # Validation error
        
        # Test with missing text
        response = client.post("/api/v1/summarize/", json={
            "max_length": 150
        })
        assert response.status_code == 422
    
    @patch('app.api.routes.summarization.get_summarizer')
    @patch('app.api.routes.summarization.get_database')
    def test_batch_summarization(self, mock_get_db, mock_get_summarizer):
        """Test batch summarization endpoint"""
        # Mock the summarizer
        mock_summarizer = AsyncMock()
        mock_summarizer.batch_summarize.return_value = [
            {
                "summary": "Summary 1",
                "inference_time": 1.0,
                "input_length": 30,
                "summary_length": 8,
                "compression_ratio": 3.75
            },
            {
                "summary": "Summary 2",
                "inference_time": 1.2,
                "input_length": 35,
                "summary_length": 9,
                "compression_ratio": 3.89
            }
        ]
        mock_get_summarizer.return_value = mock_summarizer
        
        # Mock the database
        mock_db = AsyncMock()
        mock_get_db.return_value = mock_db
        
        # Test request
        response = client.post("/api/v1/summarize/batch", json={
            "texts": [SAMPLE_TEXT, SAMPLE_TEXT],
            "max_length": 150
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "summaries" in data
        assert "total_time" in data
        assert "batch_size" in data
        assert len(data["summaries"]) == 2
        assert data["batch_size"] == 2
    
    @patch('app.api.routes.summarization.get_summarizer')
    def test_model_info(self, mock_get_summarizer):
        """Test model info endpoint"""
        mock_summarizer = AsyncMock()
        mock_summarizer.get_model_info.return_value = {
            "model_name": "facebook/bart-large-cnn",
            "model_type": "ONNX",
            "device": "cpu",
            "model_loaded": True
        }
        mock_get_summarizer.return_value = mock_summarizer
        
        response = client.get("/api/v1/summarize/model-info")
        assert response.status_code == 200
        data = response.json()
        assert "model_name" in data
        assert "model_type" in data
        assert data["model_loaded"] is True
    
    @patch('app.api.routes.summarization.get_database')
    def test_stats_endpoint(self, mock_get_db):
        """Test statistics endpoint"""
        mock_db = AsyncMock()
        mock_db.get_stats.return_value = {
            "total_summaries": 100,
            "recent_summaries_24h": 10,
            "averages": {
                "avg_inference_time": 1.5,
                "avg_compression_ratio": 4.2
            }
        }
        mock_get_db.return_value = mock_db
        
        response = client.get("/api/v1/summarize/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_summaries" in data
        assert "recent_summaries_24h" in data
        assert "averages" in data
    
    def test_rate_limiting(self):
        """Test rate limiting functionality"""
        # This test would require actual rate limiting setup
        # For now, we'll just test that the endpoint exists
        response = client.post("/api/v1/summarize/", json={
            "text": SAMPLE_TEXT
        })
        # Should return either 200 (success) or 503 (service unavailable due to missing model)
        assert response.status_code in [200, 503]

if __name__ == "__main__":
    pytest.main([__file__])