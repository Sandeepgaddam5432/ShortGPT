#!/usr/bin/env python3
"""
Advanced YouTube Video Creator Launcher
Enhanced version of ShortGPT with Google AI Studio integration
"""

import os
import sys
import logging
import argparse
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def setup_environment():
    """Setup environment variables and directories"""
    # Create necessary directories
    directories = [
        ".database",
        ".logs",
        ".logs/gpt_logs",
        ".logs/google_ai_logs",
        "temp",
        "videos",
        "app/static",
        "app/templates"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('.logs/app.log'),
            logging.StreamHandler()
        ]
    )

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import fastapi
        import uvicorn
        import requests
        import google.generativeai
        print("✅ All required dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install dependencies with: pip install -r requirements.txt")
        return False

def check_api_key():
    """Check if Google AI Studio API key is configured"""
    from shortGPT.config.google_ai_config import google_ai_config
    
    try:
        api_key = google_ai_config.get_api_key()
        if api_key:
            print("✅ Google AI Studio API key is configured")
            return True
        else:
            print("❌ Google AI Studio API key not found")
            print("Please set the GOOGLE_AI_API_KEY environment variable or configure it in the settings")
            return False
    except Exception as e:
        print(f"❌ Error checking API key: {e}")
        return False

def check_system_requirements():
    """Check if system requirements are met"""
    import subprocess
    
    # Check FFmpeg
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ FFmpeg is installed")
        else:
            print("❌ FFmpeg is not installed or not in PATH")
            return False
    except FileNotFoundError:
        print("❌ FFmpeg is not installed")
        print("Please install FFmpeg: https://ffmpeg.org/download.html")
        return False
    
    # Check ImageMagick
    try:
        result = subprocess.run(['convert', '-version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ ImageMagick is installed")
        else:
            print("❌ ImageMagick is not installed or not in PATH")
            return False
    except FileNotFoundError:
        print("❌ ImageMagick is not installed")
        print("Please install ImageMagick: https://imagemagick.org/script/download.php")
        return False
    
    return True

def launch_web_interface():
    """Launch the web interface"""
    import uvicorn
    from app.main import app
    
    print("🚀 Starting Advanced YouTube Video Creator...")
    print("📱 Web interface will be available at: http://localhost:8000")
    print("📚 API documentation available at: http://localhost:8000/docs")
    print("🔄 Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Shutting down Advanced YouTube Video Creator...")
    except Exception as e:
        print(f"❌ Error starting web interface: {e}")

def launch_legacy_interface():
    """Launch the legacy Gradio interface"""
    print("🚀 Starting legacy ShortGPT interface...")
    print("📱 Web interface will be available at: http://localhost:31415")
    print("🔄 Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        from gui.gui_gradio import ShortGptUI
        app = ShortGptUI(colab=False)
        app.launch()
    except KeyboardInterrupt:
        print("\n👋 Shutting down legacy interface...")
    except Exception as e:
        print(f"❌ Error starting legacy interface: {e}")

def main():
    """Main launcher function"""
    parser = argparse.ArgumentParser(description="Advanced YouTube Video Creator")
    parser.add_argument(
        "--legacy", 
        action="store_true", 
        help="Launch legacy ShortGPT interface instead of advanced interface"
    )
    parser.add_argument(
        "--check-only", 
        action="store_true", 
        help="Only check system requirements without launching"
    )
    
    args = parser.parse_args()
    
    print("🎬 Advanced YouTube Video Creator")
    print("=" * 50)
    
    # Setup environment
    setup_environment()
    
    # Check requirements
    print("\n🔍 Checking system requirements...")
    
    if not check_dependencies():
        sys.exit(1)
    
    if not check_system_requirements():
        sys.exit(1)
    
    if not check_api_key():
        print("\n⚠️  Warning: API key not configured. Some features may not work.")
        print("   You can configure it later in the web interface settings.")
    
    if args.check_only:
        print("\n✅ All checks completed successfully!")
        return
    
    # Launch appropriate interface
    if args.legacy:
        launch_legacy_interface()
    else:
        launch_web_interface()

if __name__ == "__main__":
    main()