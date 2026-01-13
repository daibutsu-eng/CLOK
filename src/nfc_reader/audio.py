"""
Audio Player Module

Plays sound via audio jack when IC card is read.
"""
import pygame
import structlog
from pathlib import Path
from typing import Optional


logger = structlog.get_logger(__name__)


class AudioPlayer:
    """
    Audio Player
    
    Plays WAV files using pygame.
    """
    
    def __init__(self, sound_dir: Path | str):
        """
        Initialize
        
        Args:
            sound_dir: Sound directory path
        """
        self.sound_dir = Path(sound_dir)
        self._initialized = False
        self._audio_available = True  # Audio availability
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        
    def initialize(self) -> None:
        """Initialize audio system"""
        if self._initialized:
            return
            
        try:
            # Set buffer size to prevent underflow (jitter)
            # frequency=44100, size=-16, channels=2, buffer=4096
            pygame.mixer.init(buffer=4096)
            self._initialized = True
            logger.info("Audio system initialized")
        except Exception as e:
            logger.warning(
                "Failed to initialize audio system. Sound playback disabled.",
                error=str(e)
            )
            self._audio_available = False
            # Continue without crashing
            
    def cleanup(self) -> None:
        """Clean up audio system"""
        if self._initialized:
            pygame.mixer.quit()
            self._initialized = False
            self._sounds.clear()
            logger.info("Audio system cleaned up")
            
    def load_sound(self, filename: str) -> Optional[pygame.mixer.Sound]:
        """
        Load sound effect
        
        Args:
            filename: Sound effect file name
            
        Returns:
            Loaded sound effect, None on failure
        """
        if not self._initialized:
            self.initialize()
            
        # Return None if audio is not available
        if not self._audio_available:
            return None
            
        if filename in self._sounds:
            return self._sounds[filename]
            
        sound_path = self.sound_dir / filename
        
        if not sound_path.exists():
            logger.warning("Sound file not found", path=str(sound_path))
            return None
            
        try:
            sound = pygame.mixer.Sound(str(sound_path))
            self._sounds[filename] = sound
            logger.debug("Sound loaded", filename=filename)
            return sound
        except Exception as e:
            logger.error("Failed to load sound", filename=filename, error=str(e))
            return None
            
    def play(self, filename: str, volume: float = 1.0) -> bool:
        """
        Play sound effect
        
        Args:
            filename: Sound effect file name
            volume: Volume (0.0 to 1.0)
            
        Returns:
            Whether the sound was played successfully
        """
        sound = self.load_sound(filename)
        
        if sound is None:
            return False
            
        try:
            sound.set_volume(volume)
            sound.play()
            logger.info("Played sound effect", filename=filename)
            return True
        except Exception as e:
            logger.error("Failed to play sound", filename=filename, error=str(e))
            return False
            
    def play_beep(self, beep_file: str = "beep.wav") -> bool:
        """
        Play beep sound
        
        Args:
            beep_file: Beep sound file name
            
        Returns:
            Whether the sound was played successfully
        """
        return self.play(beep_file)
