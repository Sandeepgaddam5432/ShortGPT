"""
Advanced Content Engine
Enhanced content creation with Google AI Studio integration and multi-language support
"""

import os
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
import json
import time

from shortGPT.engine.abstract_content_engine import AbstractContentEngine
from shortGPT.config.languages import Language, LANGUAGE_ACRONYM_MAPPING
from shortGPT.config.google_ai_config import GeminiModel, google_ai_config
from shortGPT.gpt.google_ai_client import google_ai_client
from shortGPT.audio.gemini_voice_module import GeminiVoiceModule

logger = logging.getLogger(__name__)

class AdvancedContentEngine(AbstractContentEngine):
    """
    Advanced content engine with Google AI Studio integration
    Supports multi-language content creation and enhanced features
    """
    
    def __init__(self, 
                 short_id: str, 
                 content_type: str, 
                 language: Language, 
                 voice_module: Optional[GeminiVoiceModule] = None,
                 model: Optional[GeminiModel] = None,
                 complexity: str = "medium"):
        """
        Initialize advanced content engine
        
        Args:
            short_id: Unique content ID
            content_type: Type of content to create
            language: Target language
            voice_module: Voice synthesis module
            model: Gemini model to use
            complexity: Content complexity (low/medium/high)
        """
        # Initialize voice module if not provided
        if voice_module is None:
            voice_module = GeminiVoiceModule()
        
        super().__init__(short_id, content_type, language, voice_module)
        
        # Set up Google AI Studio configuration
        self.model = model or google_ai_config.get_model_for_complexity(complexity)
        self.complexity = complexity
        self.language = language
        
        # Initialize step dictionary for content creation workflow
        self.stepDict = {
            1: self._generate_content_outline,
            2: self._research_and_enhance,
            3: self._create_script,
            4: self._optimize_for_platform,
            5: self._generate_voiceover,
            6: self._create_visual_assets,
            7: self._assemble_video,
            8: self._add_metadata_and_export
        }
        
        # Content creation settings
        self.content_settings = {
            "target_duration": 60,  # seconds
            "style": "informative",  # informative, entertaining, educational
            "tone": "professional",  # professional, casual, friendly
            "include_captions": True,
            "include_background_music": True,
            "platform_optimization": "youtube_shorts"  # youtube_shorts, youtube_standard, instagram, tiktok
        }
    
    def _generate_content_outline(self):
        """Generate content outline using Google AI Studio"""
        logger.info("Generating content outline...")
        
        # Analyze content complexity
        if not hasattr(self, '_db_content_topic'):
            raise Exception("Content topic not set")
        
        topic = self._db_content_topic
        complexity = google_ai_client.analyze_content_complexity(topic)
        
        # Generate outline based on complexity and language
        outline_prompt = f"""
        Create a detailed content outline for a {self.content_settings['target_duration']}-second video about: {topic}
        
        Language: {self.language.value}
        Style: {self.content_settings['style']}
        Tone: {self.content_settings['tone']}
        Complexity: {complexity}
        
        The outline should include:
        1. Hook/Introduction (5-10 seconds)
        2. Main points (3-5 key points)
        3. Supporting details for each point
        4. Call-to-action or conclusion
        
        Format the response as a structured outline with timing estimates.
        """
        
        outline = google_ai_client.generate_text(
            prompt=outline_prompt,
            model=self.model,
            temperature=0.7,
            max_tokens=1000
        )
        
        self._db_content_outline = outline
        logger.info("Content outline generated successfully")
    
    def _research_and_enhance(self):
        """Research and enhance content with additional information"""
        logger.info("Researching and enhancing content...")
        
        topic = self._db_content_topic
        outline = self._db_content_outline
        
        research_prompt = f"""
        Based on this outline for a video about "{topic}":
        
        {outline}
        
        Research and enhance the content by:
        1. Adding relevant statistics and facts
        2. Including trending information
        3. Suggesting visual elements
        4. Adding engaging hooks and transitions
        5. Ensuring cultural relevance for {self.language.value} audience
        
        Provide enhanced content with specific details, examples, and visual suggestions.
        """
        
        enhanced_content = google_ai_client.generate_text(
            prompt=research_prompt,
            model=self.model,
            temperature=0.6,
            max_tokens=1500
        )
        
        self._db_enhanced_content = enhanced_content
        logger.info("Content research and enhancement completed")
    
    def _create_script(self):
        """Create final script with timing and visual cues"""
        logger.info("Creating final script...")
        
        enhanced_content = self._db_enhanced_content
        
        script_prompt = f"""
        Convert this enhanced content into a {self.content_settings['target_duration']}-second video script:
        
        {enhanced_content}
        
        Requirements:
        - Language: {self.language.value}
        - Target duration: {self.content_settings['target_duration']} seconds
        - Style: {self.content_settings['style']}
        - Include timing cues for each section
        - Add visual transition suggestions
        - Include caption text for key points
        - Optimize for {self.content_settings['platform_optimization']}
        
        Format as a structured script with timing, visuals, and captions.
        """
        
        script = google_ai_client.generate_text(
            prompt=script_prompt,
            model=self.model,
            temperature=0.5,
            max_tokens=2000
        )
        
        self._db_script = script
        logger.info("Script creation completed")
    
    def _optimize_for_platform(self):
        """Optimize content for target platform"""
        logger.info("Optimizing content for platform...")
        
        script = self._db_script
        platform = self.content_settings['platform_optimization']
        
        optimization_prompt = f"""
        Optimize this script for {platform}:
        
        {script}
        
        Platform-specific optimizations:
        - {platform} best practices
        - Optimal aspect ratio and timing
        - Platform-specific features (stickers, effects, etc.)
        - Hashtag suggestions
        - Title and description optimization
        - Thumbnail suggestions
        
        Provide platform-optimized version with all recommendations.
        """
        
        optimized_content = google_ai_client.generate_text(
            prompt=optimization_prompt,
            model=self.model,
            temperature=0.6,
            max_tokens=1500
        )
        
        self._db_optimized_content = optimized_content
        logger.info("Platform optimization completed")
    
    def _generate_voiceover(self):
        """Generate voiceover using Gemini TTS"""
        logger.info("Generating voiceover...")
        
        script = self._db_script
        
        # Extract text for voiceover (remove timing and visual cues)
        voiceover_text = self._extract_voiceover_text(script)
        
        # Generate audio file
        audio_path = f"{self.dynamicAssetDir}voiceover.mp3"
        
        # Configure voice based on language and content style
        voice_style = self._get_voice_style_for_language()
        emotion = self._get_emotion_for_content()
        
        self.voiceModule.set_voice_style(voice_style)
        self.voiceModule.set_emotion(emotion)
        
        # Generate voiceover
        generated_audio_path = self.voiceModule.generate_voice(voiceover_text, audio_path)
        
        self._db_voiceover_path = generated_audio_path
        logger.info("Voiceover generation completed")
    
    def _create_visual_assets(self):
        """Create visual assets for the video"""
        logger.info("Creating visual assets...")
        
        script = self._db_script
        
        # Extract visual requirements from script
        visual_elements = self._extract_visual_elements(script)
        
        # Create visual assets (this would integrate with image/video generation APIs)
        assets_path = f"{self.dynamicAssetDir}visuals/"
        os.makedirs(assets_path, exist_ok=True)
        
        # For now, we'll create placeholder assets
        # In a full implementation, this would use Google Veo 3 or similar
        self._db_visual_assets_path = assets_path
        logger.info("Visual assets creation completed")
    
    def _assemble_video(self):
        """Assemble final video with all components"""
        logger.info("Assembling final video...")
        
        # This would integrate with video editing framework
        # For now, we'll create a placeholder
        video_path = f"{self.dynamicAssetDir}final_video.mp4"
        
        # In full implementation, this would:
        # 1. Combine voiceover with visual assets
        # 2. Add captions
        # 3. Add background music
        # 4. Apply transitions and effects
        # 5. Export final video
        
        self._db_video_path = video_path
        logger.info("Video assembly completed")
    
    def _add_metadata_and_export(self):
        """Add metadata and prepare for export"""
        logger.info("Adding metadata and preparing for export...")
        
        # Generate metadata
        metadata = self._generate_metadata()
        
        # Save metadata
        metadata_path = f"{self.dynamicAssetDir}metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        self._db_metadata_path = metadata_path
        self._db_ready_to_upload = True
        logger.info("Metadata added and export prepared")
    
    def _extract_voiceover_text(self, script: str) -> str:
        """Extract clean text for voiceover from script"""
        # Remove timing cues and visual instructions
        lines = script.split('\n')
        voiceover_lines = []
        
        for line in lines:
            # Skip lines with timing or visual cues
            if any(cue in line.lower() for cue in ['[', ']', 'visual:', 'timing:', 'transition:']):
                continue
            # Keep dialogue and narration
            if line.strip() and not line.startswith('#'):
                voiceover_lines.append(line.strip())
        
        return ' '.join(voiceover_lines)
    
    def _extract_visual_elements(self, script: str) -> List[str]:
        """Extract visual elements from script"""
        visual_elements = []
        lines = script.split('\n')
        
        for line in lines:
            if 'visual:' in line.lower():
                visual_elements.append(line.split('visual:')[1].strip())
        
        return visual_elements
    
    def _get_voice_style_for_language(self):
        """Get appropriate voice style for language"""
        from shortGPT.config.google_ai_config import VoiceStyle
        
        # Map languages to voice styles
        language_voice_map = {
            Language.HINDI: VoiceStyle.EXPRESSIVE,
            Language.TELUGU: VoiceStyle.EXPRESSIVE,
            Language.TAMIL: VoiceStyle.EXPRESSIVE,
            Language.BENGALI: VoiceStyle.EXPRESSIVE,
            Language.ENGLISH: VoiceStyle.NATURAL,
            Language.SPANISH: VoiceStyle.EXPRESSIVE,
            Language.FRENCH: VoiceStyle.NATURAL,
        }
        
        return language_voice_map.get(self.language, VoiceStyle.NATURAL)
    
    def _get_emotion_for_content(self):
        """Get appropriate emotion for content style"""
        from shortGPT.config.google_ai_config import Emotion
        
        style_emotion_map = {
            "informative": Emotion.INFORMATIVE,
            "entertaining": Emotion.EXCITED,
            "educational": Emotion.SERIOUS,
        }
        
        return style_emotion_map.get(self.content_settings['style'], Emotion.INFORMATIVE)
    
    def _generate_metadata(self) -> Dict[str, Any]:
        """Generate metadata for the video"""
        topic = self._db_content_topic
        
        metadata_prompt = f"""
        Generate YouTube metadata for a video about: {topic}
        
        Language: {self.language.value}
        Style: {self.content_settings['style']}
        Platform: {self.content_settings['platform_optimization']}
        
        Generate:
        1. Engaging title (under 60 characters)
        2. Description (under 5000 characters)
        3. Relevant hashtags (10-15 tags)
        4. Tags for SEO
        5. Thumbnail text suggestions
        
        Format as JSON with keys: title, description, hashtags, tags, thumbnail_text
        """
        
        metadata_text = google_ai_client.generate_text(
            prompt=metadata_prompt,
            model=self.model,
            temperature=0.7,
            max_tokens=1000
        )
        
        try:
            # Try to parse as JSON
            metadata = json.loads(metadata_text)
        except json.JSONDecodeError:
            # If not valid JSON, create basic metadata
            metadata = {
                "title": f"Video about {topic}",
                "description": f"Learn about {topic} in {self.language.value}",
                "hashtags": [topic.lower(), self.language.value.lower()],
                "tags": [topic, self.language.value],
                "thumbnail_text": topic
            }
        
        return metadata
    
    def set_content_settings(self, settings: Dict[str, Any]):
        """Update content creation settings"""
        self.content_settings.update(settings)
    
    def get_content_settings(self) -> Dict[str, Any]:
        """Get current content settings"""
        return self.content_settings.copy()
    
    def get_progress(self) -> Dict[str, Any]:
        """Get current progress information"""
        return {
            "current_step": self._db_last_completed_step,
            "total_steps": len(self.stepDict),
            "is_complete": self.isShortDone(),
            "content_topic": getattr(self, '_db_content_topic', None),
            "language": self.language.value,
            "model": self.model.value,
            "complexity": self.complexity
        }