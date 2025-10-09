# Deployment Guide

## Local Development

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- Git

### Quick Start
```bash
# Clone the repository
git clone <your-repo-url>
cd semantic-document-summarizer

# Run the startup script
./start.sh
```

### Manual Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Start services
docker-compose up -d

# Run the API
python -m app.main
```

## Production Deployment

### Docker Deployment
```bash
# Build and start all services
docker-compose up -d

# Check logs
docker-compose logs -f api

# Scale the API service
docker-compose up -d --scale api=3
```

### Cloud Deployment (AWS/GCP/Azure)

#### Using Docker
1. Build and push image to container registry
2. Deploy using container service (ECS, Cloud Run, ACI)
3. Set up managed database (MongoDB Atlas, Cloud MongoDB)
4. Configure load balancer and SSL

#### Environment Variables for Production
```bash
ENVIRONMENT=production
DEBUG=false
MONGODB_URL=mongodb://your-production-db
REDIS_URL=redis://your-production-redis
SECRET_KEY=your-secure-secret-key
```

### Performance Optimization

#### Model Optimization
- Use ONNX Runtime for 2.3x faster inference
- Enable GPU acceleration if available
- Consider model quantization for smaller memory footprint

#### Scaling
- Use multiple API instances behind load balancer
- Implement Redis for distributed rate limiting
- Use MongoDB replica sets for high availability

#### Monitoring
- Set up health checks (`/health` endpoint)
- Monitor API metrics (`/api/v1/summarize/stats`)
- Use logging for debugging and analytics

## Security Considerations

### API Security
- Enable rate limiting (configured in settings)
- Use HTTPS in production
- Implement API authentication if needed
- Validate and sanitize all inputs

### Database Security
- Use strong MongoDB credentials
- Enable MongoDB authentication
- Use connection encryption (TLS)
- Regular backups

### Infrastructure Security
- Use firewall rules to restrict access
- Keep dependencies updated
- Use secrets management for sensitive data
- Regular security audits

## Monitoring & Maintenance

### Health Checks
```bash
# API health
curl http://localhost:8000/health

# Model info
curl http://localhost:8000/api/v1/summarize/model-info

# Statistics
curl http://localhost:8000/api/v1/summarize/stats
```

### Logs
- Application logs: `logs/` directory
- Docker logs: `docker-compose logs`
- Database logs: MongoDB container logs

### Backup
- Database: Regular MongoDB backups
- Models: Backup fine-tuned models
- Configuration: Version control all config files

## Troubleshooting

### Common Issues

1. **Model Loading Fails**
   - Check available memory (BART-large requires ~1.5GB)
   - Verify internet connection for model download
   - Check disk space for model storage

2. **Database Connection Issues**
   - Verify MongoDB is running
   - Check connection string in .env
   - Ensure network connectivity

3. **Performance Issues**
   - Enable ONNX optimization
   - Use GPU if available
   - Adjust batch sizes
   - Monitor memory usage

4. **Rate Limiting**
   - Adjust `RATE_LIMIT_PER_MINUTE` in settings
   - Use Redis for distributed rate limiting
   - Implement user-based rate limiting

### Support
- Check logs for detailed error messages
- Use `/health` endpoint for system status
- Monitor resource usage (CPU, memory, disk)
- Review API documentation at `/docs`