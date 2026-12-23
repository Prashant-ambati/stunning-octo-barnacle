# 📄 Semantic Document Summarizer

[Showcase](https://prashant-ambati.github.io/Prashant-ambati/showcases/sentence-ranker/) · **[Open live app](https://prashant-ambati.github.io/stunning-octo-barnacle/)** · [App source](docs/demo.js) · No sign-in required

Paste a paragraph to rank sentences by similarity and extract the most connected ideas.

Local extractive TextRank baseline with a cosine similarity graph and damping of 0.85. The original transformer service generates abstractive summaries.

Run locally with `python3 -m http.server 8000 --directory docs` and open http://localhost:8000.

A production-grade abstractive summarization system using BART transformer model with FastAPI backend and Streamlit frontend.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://stunning-octo-barnacle-hefbzzdatffcfef5uulaju.streamlit.app/)
[![GitHub Repository](https://img.shields.io/badge/GitHub-Repository-blue?logo=github)](https://github.com/Prashant-ambati/stunning-octo-barnacle)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🚀 Live Demo

- **🎨 Frontend**: [https://stunning-octo-barnacle-hefbzzdatffcfef5uulaju.streamlit.app/](https://stunning-octo-barnacle-hefbzzdatffcfef5uulaju.streamlit.app/)
- **📂 GitHub Repository**: [https://github.com/Prashant-ambati/stunning-octo-barnacle](https://github.com/Prashant-ambati/stunning-octo-barnacle)
- **🚀 API**: Deploy to Railway/Render (instructions below)
- **📖 API Docs**: Available at `/docs` endpoint after API deployment

## ✨ Features

- 🤖 **BART-large-cnn** model for high-quality abstractive summarization
- ⚡ **Fast inference** with optimized PyTorch implementation
- 🌐 **RESTful API** with FastAPI and automatic documentation
- 🎨 **Interactive UI** with Streamlit frontend
- 📊 **Real-time metrics** and performance analytics
- 🐳 **Docker support** for easy deployment
- ☁️ **Cloud-ready** with multiple deployment options

## 🛠️ Tech Stack

- **ML**: PyTorch, HuggingFace Transformers
- **Backend**: FastAPI, Pydantic
- **Frontend**: Streamlit, Plotly
- **Deployment**: Docker, GitHub Actions

## 🏃‍♂️ Quick Start

### 🌐 Try the Live Demo
**👉 [Open Live App](https://stunning-octo-barnacle-hefbzzdatffcfef5uulaju.streamlit.app/)** - No installation required!

### Option 1: Local Setup (For development)

```bash
# Clone the repository
git clone https://github.com/Prashant-ambati/stunning-octo-barnacle.git
cd stunning-octo-barnacle

# Install API dependencies
pip install -r requirements_api.txt

# Start the API server
python app_simple.py
```

In another terminal:
```bash
# Install Streamlit dependencies
pip install -r requirements_streamlit.txt

# Start the frontend
streamlit run streamlit_app.py
```

### Option 2: Full Production Setup

```bash
# Install all dependencies
pip install -r requirements.txt

# Start services with Docker
docker-compose up -d

# Run the full API
python -m app.main
```

## 📖 API Usage

### Python Example
```python
import requests

# Summarize text
response = requests.post("http://localhost:8002/summarize", json={
    "text": "Your long document text here...",
    "max_length": 150,
    "min_length": 50
})

result = response.json()
print(f"Summary: {result['summary']}")
print(f"Compression: {result['compression_ratio']}x")
```

### cURL Example
```bash
curl -X POST "http://localhost:8002/summarize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Your text here...",
    "max_length": 150,
    "min_length": 50
  }'
```

## Project Structure

```
├── app/
│   ├── main.py              # FastAPI application
│   ├── models/              # ML model handling
│   ├── api/                 # API routes
│   ├── core/                # Configuration
│   └── database/            # MongoDB operations
├── models/                  # Trained model files
├── scripts/                 # Training and evaluation
├── tests/                   # Unit tests
├── docker-compose.yml       # Services orchestration
├── Dockerfile              # Container definition
└── requirements.txt        # Dependencies
```

## Performance

- **Speed**: 2.3× faster inference with ONNX optimization
- **Quality**: Near research-level ROUGE-L scores
- **Scalability**: Handles concurrent requests with rate limiting

## 🌐 Deployment Options

### 1. Streamlit Cloud (Frontend) ✅ DEPLOYED
[![Live Demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://stunning-octo-barnacle-hefbzzdatffcfef5uulaju.streamlit.app/)

**Status**: ✅ **LIVE** at [stunning-octo-barnacle-hefbzzdatffcfef5uulaju.streamlit.app](https://stunning-octo-barnacle-hefbzzdatffcfef5uulaju.streamlit.app/)

To deploy your own:
1. Fork this repository
2. Connect to Streamlit Cloud
3. Deploy `streamlit_app.py`
4. Update `API_URL` environment variable

### 2. Render (Full Stack)
[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com)

1. Connect your GitHub repository
2. Use the provided `render.yaml` configuration
3. Deploy both API and frontend services

### 3. Railway (API)
[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app)

1. Connect your GitHub repository
2. Railway will auto-detect the Python app
3. Uses `railway.json` configuration

### 4. Heroku (API)
```bash
# Install Heroku CLI and login
heroku create your-app-name
git push heroku main
```

### 5. Docker Hub
```bash
# Build and push
docker build -f Dockerfile.simple -t yourusername/semantic-summarizer .
docker push yourusername/semantic-summarizer
```

## 📊 Performance

- **Model**: BART-large-cnn (406M parameters)
- **Inference Speed**: ~10-15 seconds per summary (CPU)
- **Compression Ratio**: 2-5x typical reduction
- **Memory Usage**: ~1.5GB for model loading

## 🧪 Testing

```bash
# Test the model
python test_simple.py

# Test the API
python test_api.py

# Run unit tests
python -m pytest tests/ -v
```

## 📁 Project Structure

```
├── app/                     # Full production API
│   ├── main.py             # FastAPI application
│   ├── models/             # ML model handling
│   ├── api/                # API routes
│   └── database/           # MongoDB operations
├── app_simple.py           # Simplified API for deployment
├── streamlit_app.py        # Streamlit frontend
├── test_simple.py          # Basic model test
├── test_api.py            # API integration test
├── requirements_api.txt    # API dependencies
├── requirements_streamlit.txt # Frontend dependencies
├── docker-compose.yml      # Full stack deployment
├── Dockerfile.simple       # Simple API container
└── .github/workflows/      # CI/CD pipelines
```

## 🔧 Configuration

### Environment Variables
```bash
# API Configuration
API_URL=http://localhost:8002  # For Streamlit app
PORT=8002                      # API port

# Model Configuration
MODEL_NAME=facebook/bart-large-cnn
MAX_LENGTH=150
MIN_LENGTH=50
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [HuggingFace Transformers](https://huggingface.co/transformers/) for the BART model
- [FastAPI](https://fastapi.tiangolo.com/) for the excellent web framework
- [Streamlit](https://streamlit.io/) for the beautiful frontend framework

## 📞 Support

- 📧 Email: prashantambati12@gmail.com
- 🐛 Issues: [GitHub Issues](https://github.com/Prashant-ambati/stunning-octo-barnacle/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/Prashant-ambati/stunning-octo-barnacle/discussions)

---

⭐ **Star this repository if you found it helpful!**
## Browser workspace

Use the run library to save up to 12 reports in this browser and compare them side by side. Export a current run as CSV or JSON, or import a JSON report from this app. Reports include entered text and results. Review them before sharing. Uploaded image pixels are excluded.
