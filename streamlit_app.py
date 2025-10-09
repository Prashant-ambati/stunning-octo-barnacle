#!/usr/bin/env python3
"""
Streamlit frontend for the Semantic Document Summarizer
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime
import plotly.express as px
import pandas as pd

# Configuration
import os
API_URL = os.getenv("API_URL", "http://localhost:8002")  # Will be updated after Railway deployment

# Page configuration
st.set_page_config(
    page_title="Semantic Document Summarizer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .summary-box {
        background-color: #e8f4fd;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def check_api_health():
    """Check if the API is running"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except:
        return False, None

def get_model_info():
    """Get model information from API"""
    try:
        response = requests.get(f"{API_URL}/model-info", timeout=5)
        return response.json() if response.status_code == 200 else None
    except:
        return None

def summarize_text(text, max_length=150, min_length=50):
    """Call the summarization API"""
    try:
        payload = {
            "text": text,
            "max_length": max_length,
            "min_length": min_length
        }
        
        response = requests.post(f"{API_URL}/summarize", json=payload, timeout=120)
        
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, f"API Error: {response.status_code} - {response.text}"
    except Exception as e:
        return False, f"Request Error: {str(e)}"

def main():
    # Header
    st.markdown('<h1 class="main-header">📄 Semantic Document Summarizer</h1>', unsafe_allow_html=True)
    st.markdown("**Powered by BART Transformer Model**")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Health Check
        st.subheader("🔍 System Status")
        health_status, health_data = check_api_health()
        
        if health_status:
            st.success("✅ API is running")
            if health_data:
                st.json(health_data)
        else:
            st.error("❌ API is not available")
            st.warning("Please start the API server:\n```bash\npython app_simple.py\n```")
            return
        
        # Model Information
        st.subheader("🤖 Model Info")
        model_info = get_model_info()
        if model_info:
            st.json(model_info)
        
        # Summarization Parameters
        st.subheader("📊 Parameters")
        max_length = st.slider("Max Summary Length", 50, 500, 150, 10)
        min_length = st.slider("Min Summary Length", 10, 200, 50, 5)
        
        # Sample texts
        st.subheader("📝 Sample Texts")
        sample_texts = {
            "AI Technology": """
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
            "Climate Change": """
            Climate change represents one of the most pressing challenges of our time, with far-reaching consequences for 
            ecosystems, human societies, and the global economy. Rising global temperatures, primarily caused by greenhouse 
            gas emissions from human activities, have led to melting ice caps, rising sea levels, and extreme weather events. 
            The Paris Agreement, signed by nearly 200 countries, aims to limit global warming to well below 2 degrees Celsius 
            above pre-industrial levels. Renewable energy sources such as solar, wind, and hydroelectric power are becoming 
            increasingly cost-effective and widespread. Many countries have committed to achieving net-zero carbon emissions 
            by 2050. However, the transition to clean energy requires significant investment in infrastructure, technology, 
            and policy changes. Individual actions, such as reducing energy consumption, using public transportation, and 
            supporting sustainable practices, also play a crucial role in addressing climate change.
            """,
            "Remote Work": """
            The COVID-19 pandemic has fundamentally transformed the way we work, learn, and interact with one another. 
            Remote work, once considered a luxury or exception, became the norm for millions of employees worldwide. 
            Video conferencing platforms experienced unprecedented growth as businesses adapted to virtual meetings and 
            collaboration. Educational institutions rapidly shifted to online learning, highlighting both the potential 
            and limitations of digital education. The pandemic accelerated digital transformation across industries, 
            with e-commerce, telemedicine, and digital payments seeing significant adoption. Supply chains were disrupted, 
            leading to shortages and delays in various sectors. Healthcare systems were overwhelmed, emphasizing the 
            importance of pandemic preparedness and public health infrastructure. The development and distribution of 
            vaccines in record time showcased the power of scientific collaboration and innovation.
            """
        }
        
        selected_sample = st.selectbox("Choose a sample:", ["Custom"] + list(sample_texts.keys()))
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 Input Text")
        
        # Text input
        if selected_sample != "Custom":
            default_text = sample_texts[selected_sample].strip()
        else:
            default_text = ""
        
        input_text = st.text_area(
            "Enter the text you want to summarize:",
            value=default_text,
            height=400,
            placeholder="Paste your text here... (minimum 50 characters)"
        )
        
        # Input statistics
        if input_text:
            word_count = len(input_text.split())
            char_count = len(input_text)
            
            col1a, col1b = st.columns(2)
            with col1a:
                st.metric("Words", word_count)
            with col1b:
                st.metric("Characters", char_count)
        
        # Summarize button
        summarize_btn = st.button("🚀 Generate Summary", type="primary", use_container_width=True)
    
    with col2:
        st.header("📄 Summary")
        
        if summarize_btn:
            if not input_text or len(input_text.strip()) < 50:
                st.error("Please enter at least 50 characters of text to summarize.")
            else:
                with st.spinner("🔄 Generating summary... This may take a few seconds."):
                    success, result = summarize_text(input_text, max_length, min_length)
                
                if success:
                    # Display summary
                    st.markdown(f'<div class="summary-box">{result["summary"]}</div>', unsafe_allow_html=True)
                    
                    # Display metrics
                    st.subheader("📊 Summary Metrics")
                    
                    col2a, col2b, col2c = st.columns(3)
                    with col2a:
                        st.metric("Summary Words", result["summary_length"])
                    with col2b:
                        st.metric("Compression Ratio", f"{result['compression_ratio']}x")
                    with col2c:
                        st.metric("Inference Time", f"{result['inference_time']}s")
                    
                    # Visualization
                    st.subheader("📈 Comparison")
                    
                    comparison_data = pd.DataFrame({
                        'Type': ['Original', 'Summary'],
                        'Word Count': [result['input_length'], result['summary_length']],
                        'Percentage': [100, (result['summary_length'] / result['input_length']) * 100]
                    })
                    
                    fig = px.bar(
                        comparison_data, 
                        x='Type', 
                        y='Word Count',
                        title='Text Length Comparison',
                        color='Type',
                        text='Word Count'
                    )
                    fig.update_traces(texttemplate='%{text}', textposition='outside')
                    fig.update_layout(showlegend=False)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Download summary
                    st.download_button(
                        label="💾 Download Summary",
                        data=result["summary"],
                        file_name=f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain"
                    )
                    
                else:
                    st.error(f"❌ Summarization failed: {result}")
        else:
            st.info("👆 Enter text and click 'Generate Summary' to see results here.")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>Built with ❤️ using BART Transformer Model | 
        <a href='http://localhost:8002/docs' target='_blank'>API Documentation</a></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()