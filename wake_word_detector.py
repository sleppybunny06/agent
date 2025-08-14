import speech_recognition as sr
import logging
from config import Config

logger = logging.getLogger(__name__)

class WakeWordDetector:
    def __init__(self):
        self.config = Config()
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.wake_word = self.config.WAKE_WORD.lower()
        
        # Adjust for ambient noise
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            
    def detect_wake_word(self):
        """
        Listen for wake word using continuous listening
        Returns True if wake word is detected
        """
        try:
            with self.microphone as source:
                # Listen for audio with a short timeout
                audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                
            # Use Google's free speech recognition for wake word detection
            # (faster and more efficient than Whisper for short phrases)
            try:
                text = self.recognizer.recognize_google(audio).lower()
                logger.debug(f"Detected speech: {text}")
                
                # Check if wake word is in the detected text
                if self.wake_word in text:
                    return True
                    
            except sr.UnknownValueError:
                # No speech detected or couldn't understand
                pass
            except sr.RequestError as e:
                logger.error(f"Error with speech recognition service: {e}")
                
        except sr.WaitTimeoutError:
            # No audio detected within timeout - this is normal
            pass
        except Exception as e:
            logger.error(f"Error in wake word detection: {e}")
            
        return False
        
    def set_wake_word(self, new_wake_word):
        """Change the wake word"""
        self.wake_word = new_wake_word.lower()
        logger.info(f"Wake word changed to: {self.wake_word}")
        
    def test_microphone(self):
        """Test if microphone is working"""
        try:
            with self.microphone as source:
                logger.info("Testing microphone... Say something!")
                audio = self.recognizer.listen(source, timeout=5)
                
            text = self.recognizer.recognize_google(audio)
            logger.info(f"Microphone test successful. You said: {text}")
            return True
            
        except Exception as e:
            logger.error(f"Microphone test failed: {e}")
            return False