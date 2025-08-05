"""
Gemini Voice Module
Google AI Studio TTS integration for voice synthesis
"""

import os
import logging
from typing import Optional
from pathlib import Path

from shortGPT.audio.voice_module import VoiceModule
from shortGPT.config.google_ai_config import TTSModel, VoiceStyle, Emotion, google_ai_config
from shortGPT.gpt.google_ai_client import google_ai_client

logger = logging.getLogger(__name__)

class GeminiVoiceModule(VoiceModule):
    """Voice synthesis using Google AI Studio TTS"""
    
    def __init__(self, 
                 model: Optional[TTSModel] = None,
                 voice_style: Optional[VoiceStyle] = None,
                 emotion: Optional[Emotion] = None,
                 speed: float = 1.0,
                 pitch: float = 0.0):
        super().__init__()
        self.model = model or google_ai_config.get_default_tts_model()
        self.voice_style = voice_style or google_ai_config.get_voice_style()
        self.emotion = emotion or google_ai_config.get_emotion()
        self.speed = speed
        self.pitch = pitch
        self.usage_stats = {
            "characters_processed": 0,
            "audio_files_generated": 0,
            "total_duration": 0.0
        }
    
    def update_usage(self):
        """Update usage statistics"""
        # This would typically connect to Google AI Studio usage API
        # For now, we'll track locally
        pass
    
    def get_remaining_characters(self) -> int:
        """Get remaining characters for the current billing period"""
        # This would typically check Google AI Studio quota
        # For now, return a large number
        return 1000000  # 1M characters
    
    def generate_voice(self, text: str, output_file: str) -> str:
        """
        Generate voice from text using Google AI Studio TTS
        
        Args:
            text: Text to convert to speech
            output_file: Output audio file path
            
        Returns:
            Path to generated audio file
        """
        try:
            # Clean and prepare text
            cleaned_text = self._prepare_text(text)
            
            # Generate audio using Google AI Studio
            audio_path = google_ai_client.generate_tts(
                text=cleaned_text,
                output_file=output_file,
                model=self.model,
                voice_style=self.voice_style,
                emotion=self.emotion,
                speed=self.speed,
                pitch=self.pitch
            )
            
            # Update usage statistics
            self.usage_stats["characters_processed"] += len(text)
            self.usage_stats["audio_files_generated"] += 1
            
            # Estimate duration (rough calculation)
            words_per_minute = 150  # Average speaking rate
            word_count = len(text.split())
            estimated_duration = (word_count / words_per_minute) * 60
            self.usage_stats["total_duration"] += estimated_duration
            
            logger.info(f"Generated voice for {len(text)} characters, saved to {audio_path}")
            return audio_path
            
        except Exception as e:
            logger.error(f"Failed to generate voice: {e}")
            raise
    
    def _prepare_text(self, text: str) -> str:
        """
        Prepare text for TTS generation
        
        Args:
            text: Raw text input
            
        Returns:
            Cleaned text ready for TTS
        """
        # Remove extra whitespace
        text = " ".join(text.split())
        
        # Handle common abbreviations
        abbreviations = {
            "mr.": "mister",
            "mrs.": "missus",
            "dr.": "doctor",
            "vs.": "versus",
            "etc.": "et cetera",
            "i.e.": "that is",
            "e.g.": "for example",
            "a.m.": "A M",
            "p.m.": "P M",
            "u.s.": "U S",
            "u.k.": "U K"
        }
        
        for abbr, full in abbreviations.items():
            text = text.replace(abbr, full)
        
        # Handle numbers and special characters
        import re
        
        # Convert numbers to words for better pronunciation
        def number_to_words(match):
            num = int(match.group())
            if num < 20:
                return ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
                       "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"][num]
            elif num < 100:
                tens = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
                if num % 10 == 0:
                    return tens[num // 10]
                else:
                    return f"{tens[num // 10]} {number_to_words(re.match(r'\d+', str(num % 10)))}"
            else:
                return str(num)
        
        # Convert numbers to words
        text = re.sub(r'\b\d+\b', number_to_words, text)
        
        # Handle punctuation for better speech
        text = text.replace("...", " <break time='1s'/> ")
        text = text.replace("--", " <break time='0.5s'/> ")
        
        return text
    
    def set_voice_style(self, style: VoiceStyle):
        """Set voice style"""
        self.voice_style = style
    
    def set_emotion(self, emotion: Emotion):
        """Set emotion for voice"""
        self.emotion = emotion
    
    def set_speed(self, speed: float):
        """Set speech speed (0.5-2.0)"""
        self.speed = max(0.5, min(2.0, speed))
    
    def set_pitch(self, pitch: float):
        """Set pitch adjustment (-20.0 to 20.0)"""
        self.pitch = max(-20.0, min(20.0, pitch))
    
    def get_usage_stats(self) -> dict:
        """Get usage statistics"""
        return self.usage_stats.copy()
    
    def reset_usage_stats(self):
        """Reset usage statistics"""
        self.usage_stats = {
            "characters_processed": 0,
            "audio_files_generated": 0,
            "total_duration": 0.0
        }
    
    def get_available_voices(self) -> dict:
        """Get available voice options"""
        return {
            "models": [model.value for model in TTSModel],
            "voice_styles": [style.value for style in VoiceStyle],
            "emotions": [emotion.value for emotion in Emotion]
        }
    
    def create_voice_preset(self, name: str, **kwargs) -> dict:
        """
        Create a voice preset for reuse
        
        Args:
            name: Preset name
            **kwargs: Voice parameters
            
        Returns:
            Preset configuration
        """
        preset = {
            "name": name,
            "model": kwargs.get("model", self.model.value),
            "voice_style": kwargs.get("voice_style", self.voice_style.value),
            "emotion": kwargs.get("emotion", self.emotion.value),
            "speed": kwargs.get("speed", self.speed),
            "pitch": kwargs.get("pitch", self.pitch)
        }
        
        # Save preset to file
        presets_file = Path(".database/voice_presets.json")
        presets_file.parent.mkdir(exist_ok=True)
        
        presets = {}
        if presets_file.exists():
            with open(presets_file, 'r') as f:
                import json
                presets = json.load(f)
        
        presets[name] = preset
        
        with open(presets_file, 'w') as f:
            import json
            json.dump(presets, f, indent=2)
        
        return preset
    
    def load_voice_preset(self, name: str) -> bool:
        """
        Load a voice preset
        
        Args:
            name: Preset name
            
        Returns:
            True if preset loaded successfully
        """
        presets_file = Path(".database/voice_presets.json")
        
        if not presets_file.exists():
            return False
        
        with open(presets_file, 'r') as f:
            import json
            presets = json.load(f)
        
        if name not in presets:
            return False
        
        preset = presets[name]
        
        # Apply preset settings
        if "model" in preset:
            self.model = TTSModel(preset["model"])
        if "voice_style" in preset:
            self.voice_style = VoiceStyle(preset["voice_style"])
        if "emotion" in preset:
            self.emotion = Emotion(preset["emotion"])
        if "speed" in preset:
            self.speed = preset["speed"]
        if "pitch" in preset:
            self.pitch = preset["pitch"]
        
        return True