"""
Advanced YouTube Video Creator - FastAPI Web Application
Modern web interface for the enhanced ShortGPT platform
"""

import os
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
import json
import asyncio
from datetime import datetime

from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

from shortGPT.config.languages import Language
from shortGPT.config.google_ai_config import GeminiModel, TTSModel, VoiceStyle, Emotion, google_ai_config
from shortGPT.engine.advanced_content_engine import AdvancedContentEngine
from shortGPT.audio.gemini_voice_module import GeminiVoiceModule

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Advanced YouTube Video Creator",
    description="AI-powered video creation platform with Google AI Studio integration",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Templates
templates = Jinja2Templates(directory="app/templates")

# Pydantic models for API requests/responses
class ContentRequest(BaseModel):
    topic: str
    language: str
    duration: int = 60
    style: str = "informative"
    tone: str = "professional"
    platform: str = "youtube_shorts"
    model: str = "gemini-2.5-pro"
    complexity: str = "medium"
    include_captions: bool = True
    include_background_music: bool = True

class VoiceSettings(BaseModel):
    voice_style: str = "natural"
    emotion: str = "informative"
    speed: float = 1.0
    pitch: float = 0.0

class ProjectSettings(BaseModel):
    name: str
    description: str = ""
    tags: List[str] = []

# Global storage for active projects
active_projects: Dict[str, Dict] = {}

@app.get("/", response_class=HTMLResponse)
async def home(request):
    """Home page with modern UI"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/languages")
async def get_languages():
    """Get available languages"""
    languages = []
    for lang in Language:
        languages.append({
            "value": lang.value,
            "code": lang.name.lower(),
            "flag": f"flag-{lang.name.lower()}"
        })
    return {"languages": languages}

@app.get("/api/models")
async def get_models():
    """Get available AI models"""
    models = []
    for model in GeminiModel:
        models.append({
            "value": model.value,
            "name": model.name.replace("_", " ").title(),
            "description": get_model_description(model)
        })
    return {"models": models}

@app.get("/api/voice-settings")
async def get_voice_settings():
    """Get available voice settings"""
    return {
        "voice_styles": [style.value for style in VoiceStyle],
        "emotions": [emotion.value for emotion in Emotion],
        "tts_models": [model.value for model in TTSModel]
    }

@app.post("/api/create-content")
async def create_content(request: ContentRequest, background_tasks: BackgroundTasks):
    """Create new content project"""
    try:
        # Validate language
        try:
            language = Language(request.language)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid language: {request.language}")
        
        # Create unique project ID
        project_id = f"project_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Initialize content engine
        voice_module = GeminiVoiceModule()
        engine = AdvancedContentEngine(
            short_id=project_id,
            content_type="advanced_video",
            language=language,
            voice_module=voice_module,
            complexity=request.complexity
        )
        
        # Set content settings
        settings = {
            "target_duration": request.duration,
            "style": request.style,
            "tone": request.tone,
            "platform_optimization": request.platform,
            "include_captions": request.include_captions,
            "include_background_music": request.include_background_music
        }
        engine.set_content_settings(settings)
        
        # Set content topic
        engine._db_content_topic = request.topic
        
        # Store project info
        active_projects[project_id] = {
            "engine": engine,
            "request": request.dict(),
            "status": "created",
            "progress": 0,
            "created_at": datetime.now().isoformat()
        }
        
        # Start content creation in background
        background_tasks.add_task(create_content_background, project_id)
        
        return {
            "project_id": project_id,
            "status": "created",
            "message": "Content creation started"
        }
        
    except Exception as e:
        logger.error(f"Error creating content: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def create_content_background(project_id: str):
    """Background task for content creation"""
    try:
        project = active_projects[project_id]
        engine = project["engine"]
        
        project["status"] = "processing"
        
        # Execute content creation steps
        for step, message in engine.makeContent():
            project["progress"] = (step / engine.get_total_steps()) * 100
            project["current_step"] = step
            project["current_message"] = message
            
            # Add delay to simulate processing
            await asyncio.sleep(2)
        
        project["status"] = "completed"
        project["video_path"] = engine.get_video_output_path()
        project["metadata_path"] = getattr(engine, '_db_metadata_path', None)
        
        logger.info(f"Content creation completed for project {project_id}")
        
    except Exception as e:
        logger.error(f"Error in background content creation: {e}")
        project["status"] = "error"
        project["error"] = str(e)

@app.get("/api/project/{project_id}")
async def get_project_status(project_id: str):
    """Get project status and progress"""
    if project_id not in active_projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project = active_projects[project_id]
    engine = project["engine"]
    
    return {
        "project_id": project_id,
        "status": project["status"],
        "progress": project.get("progress", 0),
        "current_step": project.get("current_step", 0),
        "current_message": project.get("current_message", ""),
        "video_path": project.get("video_path"),
        "metadata_path": project.get("metadata_path"),
        "error": project.get("error"),
        "created_at": project["created_at"],
        "settings": engine.get_content_settings(),
        "progress_info": engine.get_progress()
    }

@app.get("/api/projects")
async def get_all_projects():
    """Get all active projects"""
    projects = []
    for project_id, project in active_projects.items():
        projects.append({
            "project_id": project_id,
            "status": project["status"],
            "progress": project.get("progress", 0),
            "created_at": project["created_at"],
            "topic": project["request"]["topic"],
            "language": project["request"]["language"]
        })
    return {"projects": projects}

@app.delete("/api/project/{project_id}")
async def delete_project(project_id: str):
    """Delete a project"""
    if project_id not in active_projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    del active_projects[project_id]
    return {"message": "Project deleted successfully"}

@app.post("/api/voice-test")
async def test_voice(settings: VoiceSettings, text: str = Form(...)):
    """Test voice generation with given settings"""
    try:
        voice_module = GeminiVoiceModule()
        
        # Apply settings
        voice_module.set_voice_style(VoiceStyle(settings.voice_style))
        voice_module.set_emotion(Emotion(settings.emotion))
        voice_module.set_speed(settings.speed)
        voice_module.set_pitch(settings.pitch)
        
        # Generate test audio
        output_path = f"temp_voice_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
        audio_path = voice_module.generate_voice(text, output_path)
        
        return {
            "audio_path": audio_path,
            "message": "Voice test generated successfully"
        }
        
    except Exception as e:
        logger.error(f"Error in voice test: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/config")
async def get_config():
    """Get current configuration"""
    return {
        "google_ai_config": {
            "default_model": google_ai_config.get_default_model().value,
            "default_tts_model": google_ai_config.get_default_tts_model().value,
            "voice_style": google_ai_config.get_voice_style().value,
            "emotion": google_ai_config.get_emotion().value,
            "rate_limit": google_ai_config.get_rate_limit(),
            "max_tokens": google_ai_config.get_max_tokens(),
            "temperature": google_ai_config.get_temperature(),
            "deep_think_enabled": google_ai_config.is_deep_think_enabled(),
            "cost_optimization": google_ai_config.is_cost_optimization_enabled()
        }
    }

@app.post("/api/config")
async def update_config(config: Dict[str, Any]):
    """Update configuration"""
    try:
        if "default_model" in config:
            google_ai_config.set_default_model(GeminiModel(config["default_model"]))
        if "default_tts_model" in config:
            google_ai_config.set_default_tts_model(TTSModel(config["default_tts_model"]))
        if "voice_style" in config:
            google_ai_config.set_voice_style(VoiceStyle(config["voice_style"]))
        if "emotion" in config:
            google_ai_config.set_emotion(Emotion(config["emotion"]))
        if "rate_limit" in config:
            google_ai_config.set_rate_limit(config["rate_limit"])
        if "max_tokens" in config:
            google_ai_config.set_max_tokens(config["max_tokens"])
        if "temperature" in config:
            google_ai_config.set_temperature(config["temperature"])
        if "deep_think_enabled" in config:
            google_ai_config.set_deep_think_enabled(config["deep_think_enabled"])
        if "cost_optimization" in config:
            google_ai_config.set_cost_optimization(config["cost_optimization"])
        
        return {"message": "Configuration updated successfully"}
        
    except Exception as e:
        logger.error(f"Error updating config: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def get_model_description(model: GeminiModel) -> str:
    """Get description for a model"""
    descriptions = {
        GeminiModel.GEMINI_2_5_PRO: "High quality, advanced reasoning for complex tasks",
        GeminiModel.GEMINI_2_5_FLASH: "Cost-effective, fast processing for simple tasks",
        GeminiModel.GEMINI_2_5_PRO_DEEP_THINK: "Enhanced reasoning with deep analysis"
    }
    return descriptions.get(model, "AI model for content generation")

if __name__ == "__main__":
    # Create necessary directories
    os.makedirs("app/static", exist_ok=True)
    os.makedirs("app/templates", exist_ok=True)
    os.makedirs("temp", exist_ok=True)
    
    # Run the application
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )