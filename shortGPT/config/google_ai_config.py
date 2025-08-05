"""
Google AI Studio Configuration Module
Handles API keys, model selection, and configuration for Google AI Studio integration
"""

import os
from enum import Enum
from typing import Dict, Optional
import json
from pathlib import Path

class GeminiModel(Enum):
    """Available Gemini models for different use cases"""
    GEMINI_2_5_PRO = "gemini-2.5-pro"
    GEMINI_2_5_FLASH = "gemini-2.5-flash"
    GEMINI_2_5_PRO_DEEP_THINK = "gemini-2.5-pro-deep-think"

class TTSModel(Enum):
    """Available TTS models"""
    GEMINI_TTS_PRO = "gemini-tts-pro"
    GEMINI_TTS_FLASH = "gemini-tts-flash"

class VoiceStyle(Enum):
    """Voice style options for TTS"""
    NATURAL = "natural"
    EXPRESSIVE = "expressive"
    CALM = "calm"
    ENERGETIC = "energetic"

class Emotion(Enum):
    """Emotion options for TTS"""
    HAPPY = "happy"
    SERIOUS = "serious"
    EXCITED = "excited"
    INFORMATIVE = "informative"

class GoogleAIConfig:
    """Configuration manager for Google AI Studio integration"""
    
    def __init__(self):
        self.config_file = Path(".database/google_ai_config.json")
        self.config_file.parent.mkdir(exist_ok=True)
        self._load_config()
    
    def _load_config(self):
        """Load configuration from file"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        else:
            self.config = {
                "api_key": "",
                "default_model": GeminiModel.GEMINI_2_5_PRO.value,
                "default_tts_model": TTSModel.GEMINI_TTS_PRO.value,
                "default_voice_style": VoiceStyle.NATURAL.value,
                "default_emotion": Emotion.INFORMATIVE.value,
                "rate_limit_per_minute": 60,
                "max_tokens_per_request": 4000,
                "temperature": 0.7,
                "enable_deep_think": False,
                "cost_optimization": True
            }
            self._save_config()
    
    def _save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def get_api_key(self) -> str:
        """Get Google AI Studio API key"""
        api_key = os.getenv("GOOGLE_AI_API_KEY") or self.config.get("api_key", "")
        if not api_key:
            raise ValueError("Google AI Studio API key not found. Please set GOOGLE_AI_API_KEY environment variable or configure it in the settings.")
        return api_key
    
    def set_api_key(self, api_key: str):
        """Set Google AI Studio API key"""
        self.config["api_key"] = api_key
        self._save_config()
    
    def get_default_model(self) -> GeminiModel:
        """Get default Gemini model"""
        return GeminiModel(self.config.get("default_model", GeminiModel.GEMINI_2_5_PRO.value))
    
    def set_default_model(self, model: GeminiModel):
        """Set default Gemini model"""
        self.config["default_model"] = model.value
        self._save_config()
    
    def get_default_tts_model(self) -> TTSModel:
        """Get default TTS model"""
        return TTSModel(self.config.get("default_tts_model", TTSModel.GEMINI_TTS_PRO.value))
    
    def set_default_tts_model(self, model: TTSModel):
        """Set default TTS model"""
        self.config["default_tts_model"] = model.value
        self._save_config()
    
    def get_voice_style(self) -> VoiceStyle:
        """Get default voice style"""
        return VoiceStyle(self.config.get("default_voice_style", VoiceStyle.NATURAL.value))
    
    def set_voice_style(self, style: VoiceStyle):
        """Set default voice style"""
        self.config["default_voice_style"] = style.value
        self._save_config()
    
    def get_emotion(self) -> Emotion:
        """Get default emotion"""
        return Emotion(self.config.get("default_emotion", Emotion.INFORMATIVE.value))
    
    def set_emotion(self, emotion: Emotion):
        """Set default emotion"""
        self.config["default_emotion"] = emotion.value
        self._save_config()
    
    def get_rate_limit(self) -> int:
        """Get rate limit per minute"""
        return self.config.get("rate_limit_per_minute", 60)
    
    def set_rate_limit(self, limit: int):
        """Set rate limit per minute"""
        self.config["rate_limit_per_minute"] = limit
        self._save_config()
    
    def get_max_tokens(self) -> int:
        """Get max tokens per request"""
        return self.config.get("max_tokens_per_request", 4000)
    
    def set_max_tokens(self, tokens: int):
        """Set max tokens per request"""
        self.config["max_tokens_per_request"] = tokens
        self._save_config()
    
    def get_temperature(self) -> float:
        """Get temperature setting"""
        return self.config.get("temperature", 0.7)
    
    def set_temperature(self, temp: float):
        """Set temperature setting"""
        self.config["temperature"] = temp
        self._save_config()
    
    def is_deep_think_enabled(self) -> bool:
        """Check if deep think mode is enabled"""
        return self.config.get("enable_deep_think", False)
    
    def set_deep_think_enabled(self, enabled: bool):
        """Set deep think mode"""
        self.config["enable_deep_think"] = enabled
        self._save_config()
    
    def is_cost_optimization_enabled(self) -> bool:
        """Check if cost optimization is enabled"""
        return self.config.get("cost_optimization", True)
    
    def set_cost_optimization(self, enabled: bool):
        """Set cost optimization"""
        self.config["cost_optimization"] = enabled
        self._save_config()
    
    def get_model_for_complexity(self, complexity: str) -> GeminiModel:
        """Get appropriate model based on content complexity"""
        if complexity == "high":
            return GeminiModel.GEMINI_2_5_PRO_DEEP_THINK if self.is_deep_think_enabled() else GeminiModel.GEMINI_2_5_PRO
        elif complexity == "medium":
            return GeminiModel.GEMINI_2_5_PRO
        else:
            return GeminiModel.GEMINI_2_5_FLASH if self.is_cost_optimization_enabled() else GeminiModel.GEMINI_2_5_PRO
    
    def get_tts_model_for_quality(self, quality: str) -> TTSModel:
        """Get appropriate TTS model based on quality requirement"""
        if quality == "premium":
            return TTSModel.GEMINI_TTS_PRO
        else:
            return TTSModel.GEMINI_TTS_FLASH if self.is_cost_optimization_enabled() else TTSModel.GEMINI_TTS_PRO

# Global configuration instance
google_ai_config = GoogleAIConfig()