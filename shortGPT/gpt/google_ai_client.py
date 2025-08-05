"""
Google AI Studio Client Module
Handles communication with Google AI Studio API for text generation and TTS
"""

import json
import time
import logging
from typing import Dict, List, Optional, Any
import requests
from pathlib import Path

from shortGPT.config.google_ai_config import google_ai_config, GeminiModel, TTSModel, VoiceStyle, Emotion

logger = logging.getLogger(__name__)

class GoogleAIClient:
    """Client for Google AI Studio API integration"""
    
    def __init__(self):
        self.api_key = google_ai_config.get_api_key()
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key
        })
        self.rate_limiter = RateLimiter(google_ai_config.get_rate_limit())
    
    def generate_text(self, 
                     prompt: str, 
                     system_prompt: str = "",
                     model: Optional[GeminiModel] = None,
                     temperature: Optional[float] = None,
                     max_tokens: Optional[int] = None,
                     conversation: Optional[List[Dict]] = None) -> str:
        """
        Generate text using Google AI Studio
        
        Args:
            prompt: User prompt
            system_prompt: System prompt for context
            model: Gemini model to use
            temperature: Creativity level (0.0-1.0)
            max_tokens: Maximum tokens to generate
            conversation: Previous conversation context
            
        Returns:
            Generated text response
        """
        if model is None:
            model = google_ai_config.get_default_model()
        
        if temperature is None:
            temperature = google_ai_config.get_temperature()
        
        if max_tokens is None:
            max_tokens = google_ai_config.get_max_tokens()
        
        # Prepare messages
        messages = []
        
        if system_prompt:
            messages.append({
                "role": "user",
                "parts": [{"text": system_prompt}]
            })
            messages.append({
                "role": "model",
                "parts": [{"text": "I understand. I will follow the system instructions provided."}]
            })
        
        if conversation:
            messages.extend(conversation)
        
        messages.append({
            "role": "user",
            "parts": [{"text": prompt}]
        })
        
        # Prepare request payload
        payload = {
            "contents": messages,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
                "topP": 0.8,
                "topK": 40
            }
        }
        
        # Add safety settings
        payload["safetySettings"] = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            }
        ]
        
        # Add deep think mode if enabled
        if model == GeminiModel.GEMINI_2_5_PRO_DEEP_THINK and google_ai_config.is_deep_think_enabled():
            payload["generationConfig"]["responseStyle"] = "DEEP_THINK"
        
        # Make API request
        url = f"{self.base_url}/models/{model.value}:generateContent"
        
        try:
            self.rate_limiter.wait_if_needed()
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            
            if "candidates" in result and len(result["candidates"]) > 0:
                generated_text = result["candidates"][0]["content"]["parts"][0]["text"]
                
                # Log the interaction
                self._log_interaction(prompt, generated_text, model.value)
                
                return generated_text.strip()
            else:
                raise Exception("No response generated from Google AI Studio")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Google AI Studio API error: {e}")
            raise Exception(f"Failed to communicate with Google AI Studio: {e}")
        except Exception as e:
            logger.error(f"Unexpected error in text generation: {e}")
            raise
    
    def generate_tts(self, 
                    text: str, 
                    output_file: str,
                    model: Optional[TTSModel] = None,
                    voice_style: Optional[VoiceStyle] = None,
                    emotion: Optional[Emotion] = None,
                    speed: float = 1.0,
                    pitch: float = 0.0) -> str:
        """
        Generate speech using Google AI Studio TTS
        
        Args:
            text: Text to convert to speech
            output_file: Output audio file path
            model: TTS model to use
            voice_style: Voice style
            emotion: Emotion for the voice
            speed: Speech speed (0.5-2.0)
            pitch: Pitch adjustment (-20.0 to 20.0)
            
        Returns:
            Path to generated audio file
        """
        if model is None:
            model = google_ai_config.get_default_tts_model()
        
        if voice_style is None:
            voice_style = google_ai_config.get_voice_style()
        
        if emotion is None:
            emotion = google_ai_config.get_emotion()
        
        # Prepare SSML with voice customization
        ssml = f"""
        <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis">
            <voice name="{model.value}" style="{voice_style.value}" emotion="{emotion.value}">
                <prosody rate="{speed}" pitch="{pitch}st">
                    {text}
                </prosody>
            </voice>
        </speak>
        """
        
        # Prepare request payload
        payload = {
            "input": {
                "ssml": ssml
            },
            "voice": {
                "name": model.value,
                "ssmlGender": "NEUTRAL"
            },
            "audioConfig": {
                "audioEncoding": "MP3",
                "speakingRate": speed,
                "pitch": pitch,
                "volumeGainDb": 0.0
            }
        }
        
        # Make API request
        url = f"{self.base_url}/models/{model.value}:synthesize"
        
        try:
            self.rate_limiter.wait_if_needed()
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            
            if "audioContent" in result:
                # Decode base64 audio content
                import base64
                audio_data = base64.b64decode(result["audioContent"])
                
                # Save to file
                output_path = Path(output_file)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(output_path, "wb") as f:
                    f.write(audio_data)
                
                logger.info(f"TTS audio saved to: {output_path}")
                return str(output_path)
            else:
                raise Exception("No audio content in response")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Google AI Studio TTS API error: {e}")
            raise Exception(f"Failed to generate TTS: {e}")
        except Exception as e:
            logger.error(f"Unexpected error in TTS generation: {e}")
            raise
    
    def analyze_content_complexity(self, text: str) -> str:
        """
        Analyze content complexity to determine appropriate model
        
        Args:
            text: Text to analyze
            
        Returns:
            Complexity level: "low", "medium", or "high"
        """
        analysis_prompt = f"""
        Analyze the following text and determine its complexity level.
        Consider factors like:
        - Technical terminology
        - Sentence structure
        - Conceptual depth
        - Specialized knowledge required
        
        Text: {text}
        
        Respond with only: low, medium, or high
        """
        
        try:
            response = self.generate_text(
                prompt=analysis_prompt,
                model=GeminiModel.GEMINI_2_5_FLASH,  # Use flash for quick analysis
                temperature=0.3,
                max_tokens=10
            )
            
            complexity = response.strip().lower()
            if complexity in ["low", "medium", "high"]:
                return complexity
            else:
                return "medium"  # Default to medium
                
        except Exception as e:
            logger.warning(f"Failed to analyze content complexity: {e}")
            return "medium"  # Default to medium
    
    def _log_interaction(self, prompt: str, response: str, model: str):
        """Log API interaction for debugging and analytics"""
        log_dir = Path(".logs/google_ai_logs")
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_entry = {
            "timestamp": time.time(),
            "model": model,
            "prompt": prompt,
            "response": response,
            "tokens_estimated": len(prompt.split()) + len(response.split())
        }
        
        log_file = log_dir / f"interaction_{int(time.time())}.json"
        with open(log_file, 'w') as f:
            json.dump(log_entry, f, indent=2)


class RateLimiter:
    """Rate limiter for API calls"""
    
    def __init__(self, calls_per_minute: int):
        self.calls_per_minute = calls_per_minute
        self.calls = []
    
    def wait_if_needed(self):
        """Wait if rate limit would be exceeded"""
        now = time.time()
        
        # Remove calls older than 1 minute
        self.calls = [call_time for call_time in self.calls if now - call_time < 60]
        
        if len(self.calls) >= self.calls_per_minute:
            # Wait until we can make another call
            sleep_time = 60 - (now - self.calls[0])
            if sleep_time > 0:
                time.sleep(sleep_time)
                self.calls = []  # Reset after waiting
        
        self.calls.append(now)


# Global client instance
google_ai_client = GoogleAIClient()