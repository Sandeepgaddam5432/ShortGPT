# 🎬 Advanced YouTube Video Creator

## Overview

The **Advanced YouTube Video Creator** is a comprehensive, AI-powered video creation platform built on top of the original ShortGPT project. This enhanced version integrates Google AI Studio capabilities, supports multiple Indian languages, and provides a modern web interface for professional video content creation.

## ✨ Key Features

### 🤖 Google AI Studio Integration
- **Gemini 2.5 Pro**: High-quality content generation with advanced reasoning
- **Gemini 2.5 Flash**: Cost-effective, fast processing for simple tasks
- **Gemini 2.5 Pro Deep Think**: Enhanced reasoning with deep analysis
- **Dynamic model selection** based on content complexity
- **Intelligent content analysis** and optimization

### 🌍 Multi-Language Support
- **Comprehensive Indian language support**: Hindi, Telugu, Tamil, Kannada, Malayalam, Bengali, Gujarati, Marathi, Punjabi, Urdu
- **Mixed-language content**: Hinglish, Tengalish, Tamilish, etc.
- **Auto-language detection** from input text
- **Localized content adaptation** for regional preferences

### 🎤 Advanced TTS Integration
- **Gemini TTS Pro**: Premium quality speech synthesis
- **Gemini TTS Flash**: Cost-effective voice generation
- **Voice customization**: Natural, Expressive, Calm, Energetic styles
- **Emotion control**: Happy, Serious, Excited, Informative
- **Speed and pitch adjustment** for perfect voice output
- **SSML support** for advanced speech control

### 🎥 Enhanced Video Generation
- **Google Veo 3 Integration** (planned)
- **Multi-modal content creation**: Text-to-video, image-to-video, audio-driven
- **Video style options**: YouTube Shorts (9:16), Standard YouTube (16:9), custom ratios
- **Advanced editing capabilities**: Automatic transitions, dynamic overlays, background music
- **Subtitle generation** with styling options

### 🖥️ Modern Web Interface
- **Responsive design** with dark/light theme support
- **Step-by-step video creation wizard**
- **Real-time preview capabilities**
- **Drag-and-drop asset management**
- **Advanced settings panel** with model selection
- **Progress tracking** with detailed status updates
- **Batch processing** for multiple videos

### 📊 Content Management System
- **Project management**: Save, load, and version control
- **Template system** for quick creation
- **Asset library** with built-in stock footage
- **AI-powered asset recommendations**
- **Content optimization**: SEO-friendly titles, hashtag suggestions

### 🔧 Advanced AI Features
- **Intelligent content analysis**: Topic research, trending analysis
- **Competitor content analysis**
- **Audience engagement prediction**
- **Automated optimization**: A/B testing, performance analytics
- **Multi-platform adaptation**: Format optimization for different platforms

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+**
2. **FFmpeg** - [Installation Guide](https://ffmpeg.org/download.html)
3. **ImageMagick** - [Installation Guide](https://imagemagick.org/script/download.php)
4. **Google AI Studio API Key** - [Get API Key](https://aistudio.google.com/)

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd advanced-youtube-video-creator
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up API key**
   ```bash
   export GOOGLE_AI_API_KEY="your-api-key-here"
   ```

4. **Run the application**
   ```bash
   python runAdvancedVideoCreator.py
   ```

5. **Access the web interface**
   - Open your browser and go to: `http://localhost:8000`
   - API documentation: `http://localhost:8000/docs`

## 📖 Usage Guide

### Creating Your First Video

1. **Open the web interface** at `http://localhost:8000`

2. **Fill in the video details**:
   - **Topic**: Enter your video topic (e.g., "How to make perfect coffee")
   - **Language**: Select your target language
   - **Duration**: Choose video length (15-600 seconds)
   - **Style**: Informative, Entertaining, or Educational
   - **Platform**: YouTube Shorts, Standard YouTube, Instagram, TikTok

3. **Configure voice settings** (optional):
   - **Voice Style**: Natural, Expressive, Calm, Energetic
   - **Emotion**: Happy, Serious, Excited, Informative
   - **Speed**: Adjust speech rate (0.5x - 2.0x)
   - **Test Voice**: Preview the voice before creating

4. **Click "Create Video"** and watch the AI work its magic!

### Advanced Features

#### Model Selection
- **Gemini 2.5 Pro**: Best for complex, research-heavy content
- **Gemini 2.5 Flash**: Ideal for simple, quick content
- **Gemini 2.5 Pro Deep Think**: For content requiring deep analysis

#### Language Support
The platform supports all major Indian languages:
- **Hindi** (हिंदी)
- **Telugu** (తెలుగు)
- **Tamil** (தமிழ்)
- **Kannada** (ಕನ್ನಡ)
- **Malayalam** (മലയാളം)
- **Bengali** (বাংলা)
- **Gujarati** (ગુજરાતી)
- **Marathi** (मराठी)
- **Punjabi** (ਪੰਜਾਬੀ)
- **Urdu** (اردو)

#### Mixed Language Content
Create content that combines languages naturally:
- **Hinglish**: Hindi + English
- **Tengalish**: Telugu + English
- **Tamilish**: Tamil + English
- And more...

## ⚙️ Configuration

### API Settings
Access settings through the web interface or configure directly:

```python
from shortGPT.config.google_ai_config import google_ai_config

# Set API key
google_ai_config.set_api_key("your-api-key")

# Configure default model
google_ai_config.set_default_model(GeminiModel.GEMINI_2_5_PRO)

# Set rate limits
google_ai_config.set_rate_limit(60)  # calls per minute

# Enable cost optimization
google_ai_config.set_cost_optimization(True)
```

### Voice Settings
Customize voice synthesis parameters:

```python
from shortGPT.audio.gemini_voice_module import GeminiVoiceModule

voice_module = GeminiVoiceModule()
voice_module.set_voice_style(VoiceStyle.EXPRESSIVE)
voice_module.set_emotion(Emotion.EXCITED)
voice_module.set_speed(1.2)
voice_module.set_pitch(2.0)
```

## 🏗️ Architecture

### Core Components

1. **Google AI Studio Integration** (`shortGPT/gpt/google_ai_client.py`)
   - Handles all communication with Google AI Studio
   - Manages rate limiting and error handling
   - Provides content complexity analysis

2. **Advanced Content Engine** (`shortGPT/engine/advanced_content_engine.py`)
   - Orchestrates the entire video creation process
   - Supports multi-language content generation
   - Integrates with various AI models

3. **Gemini Voice Module** (`shortGPT/audio/gemini_voice_module.py`)
   - High-quality text-to-speech synthesis
   - Voice customization and emotion control
   - SSML support for advanced speech features

4. **Modern Web Interface** (`app/main.py`)
   - FastAPI-based REST API
   - Real-time progress tracking
   - Responsive frontend with Tailwind CSS

### File Structure
```
advanced-youtube-video-creator/
├── app/                          # Web application
│   ├── main.py                   # FastAPI application
│   ├── static/                   # Static assets
│   └── templates/                # HTML templates
├── shortGPT/                     # Core engine
│   ├── config/                   # Configuration
│   ├── engine/                   # Content engines
│   ├── gpt/                      # AI integration
│   ├── audio/                    # Voice synthesis
│   └── ...
├── requirements.txt              # Dependencies
├── runAdvancedVideoCreator.py   # Launcher script
└── README_ADVANCED.md          # This file
```

## 🔧 Development

### Running in Development Mode
```bash
# Install development dependencies
pip install -r requirements.txt

# Run with auto-reload
python runAdvancedVideoCreator.py

# Or run directly with uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### API Documentation
The platform provides comprehensive API documentation:
- **Interactive docs**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Testing
```bash
# Run tests
pytest

# Run with coverage
pytest --cov=shortGPT --cov=app
```

## 📊 Performance Metrics

### Success Criteria
- **Performance**: Sub-5 minute video generation for standard content
- **Quality**: Professional-grade output comparable to manual creation
- **Usability**: One-click video creation from simple text input
- **Scalability**: Support for 100+ concurrent users
- **Cost Efficiency**: 50% cost reduction compared to existing solutions

### Monitoring
- **API usage tracking** and cost optimization
- **Performance analytics** and bottleneck identification
- **User engagement metrics** and feature usage
- **Error tracking** and automatic recovery

## 🔒 Security & Privacy

### Data Protection
- **Secure API key management** with environment variables
- **User data protection** and privacy compliance
- **Content moderation** and safety checks
- **Backup and recovery** systems

### Best Practices
- Never commit API keys to version control
- Use environment variables for sensitive data
- Regularly update dependencies for security patches
- Monitor API usage to prevent abuse

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Commit your changes**: `git commit -m 'Add amazing feature'`
4. **Push to the branch**: `git push origin feature/amazing-feature`
5. **Open a Pull Request**

### Development Guidelines
- Follow PEP 8 style guidelines
- Add tests for new features
- Update documentation for API changes
- Ensure backward compatibility

## 📚 Documentation

### Additional Resources
- **API Reference**: `http://localhost:8000/docs`
- **Video Tutorials**: Coming soon
- **Community Support**: GitHub Discussions
- **Developer Guide**: Detailed technical documentation

### Troubleshooting

#### Common Issues

1. **API Key Not Found**
   ```bash
   export GOOGLE_AI_API_KEY="your-api-key"
   ```

2. **FFmpeg Not Found**
   ```bash
   # Ubuntu/Debian
   sudo apt install ffmpeg
   
   # macOS
   brew install ffmpeg
   
   # Windows
   # Download from https://ffmpeg.org/download.html
   ```

3. **ImageMagick Not Found**
   ```bash
   # Ubuntu/Debian
   sudo apt install imagemagick
   
   # macOS
   brew install imagemagick
   
   # Windows
   # Download from https://imagemagick.org/script/download.php
   ```

4. **Port Already in Use**
   ```bash
   # Change port in app/main.py or use different port
   uvicorn app.main:app --port 8001
   ```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Original ShortGPT Team**: For the excellent foundation
- **Google AI Studio**: For providing cutting-edge AI capabilities
- **Open Source Community**: For the amazing tools and libraries

## 📞 Support

- **GitHub Issues**: For bug reports and feature requests
- **Discord**: For community support and discussions
- **Email**: For business inquiries and partnerships

---

**Made with ❤️ for content creators worldwide**

*Transform your ideas into engaging videos with the power of AI!*