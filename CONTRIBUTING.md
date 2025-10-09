# Contributing to Semantic Document Summarizer

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## 🚀 Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/semantic-document-summarizer.git`
3. Create a virtual environment: `python -m venv venv`
4. Activate it: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)
5. Install dependencies: `pip install -r requirements.txt`

## 🛠️ Development Setup

### Running Tests
```bash
# Test the model
python test_simple.py

# Test the API
python test_api.py

# Run unit tests
python -m pytest tests/ -v
```

### Code Style
- Follow PEP 8 guidelines
- Use type hints where possible
- Add docstrings to functions and classes
- Keep functions focused and small

### Testing
- Write tests for new features
- Ensure all tests pass before submitting PR
- Test both API and model functionality

## 📝 Pull Request Process

1. Create a feature branch: `git checkout -b feature/your-feature-name`
2. Make your changes
3. Add tests for new functionality
4. Update documentation if needed
5. Commit with clear messages: `git commit -m "Add: brief description"`
6. Push to your fork: `git push origin feature/your-feature-name`
7. Create a Pull Request

## 🐛 Bug Reports

When reporting bugs, please include:
- Python version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Error messages/logs

## 💡 Feature Requests

For new features:
- Describe the use case
- Explain why it would be valuable
- Consider implementation complexity
- Discuss potential alternatives

## 🏷️ Issue Labels

- `bug`: Something isn't working
- `enhancement`: New feature or request
- `documentation`: Improvements to docs
- `good first issue`: Good for newcomers
- `help wanted`: Extra attention needed

## 📋 Code Review Guidelines

- Be respectful and constructive
- Focus on the code, not the person
- Explain the "why" behind suggestions
- Test the changes locally when possible

## 🎯 Areas for Contribution

- **Model Improvements**: Fine-tuning, optimization
- **API Features**: New endpoints, better error handling
- **Frontend**: UI/UX improvements, new visualizations
- **Documentation**: Tutorials, examples, API docs
- **Testing**: More comprehensive test coverage
- **Performance**: Speed optimizations, memory usage
- **Deployment**: New platform support, CI/CD improvements

## 📚 Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [HuggingFace Transformers](https://huggingface.co/docs/transformers/)
- [PyTorch Documentation](https://pytorch.org/docs/)

## 🤝 Community

- Be welcoming to newcomers
- Help others learn and grow
- Share knowledge and best practices
- Celebrate contributions of all sizes

Thank you for contributing! 🎉