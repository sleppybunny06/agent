import speech_recognition as sr
import openai
import threading
import time
import queue
import logging
from config import Config
from task_handlers import TaskHandler
from wake_word_detector import WakeWordDetector

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoiceAgent:
    def __init__(self):
        self.config = Config()
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.task_handler = TaskHandler()
        self.wake_word_detector = WakeWordDetector()
        self.is_listening = False
        self.command_queue = queue.Queue()
        
        # Initialize OpenAI client
        self.openai_client = openai.OpenAI(api_key=self.config.OPENAI_API_KEY)
        
        # Adjust for ambient noise
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
            
    def start_listening(self):
        """Start the voice agent with wake word detection"""
        logger.info("Voice Agent started. Listening for wake word...")
        self.is_listening = True
        
        # Start wake word detection in a separate thread
        wake_word_thread = threading.Thread(target=self._wake_word_loop)
        wake_word_thread.daemon = True
        wake_word_thread.start()
        
        # Start command processing thread
        command_thread = threading.Thread(target=self._process_commands)
        command_thread.daemon = True
        command_thread.start()
        
    def stop_listening(self):
        """Stop the voice agent"""
        self.is_listening = False
        logger.info("Voice Agent stopped.")
        
    def _wake_word_loop(self):
        """Continuously listen for wake word"""
        while self.is_listening:
            try:
                if self.wake_word_detector.detect_wake_word():
                    logger.info("Wake word detected! Listening for command...")
                    self._listen_for_command()
            except Exception as e:
                logger.error(f"Error in wake word detection: {e}")
                time.sleep(1)
                
    def _listen_for_command(self):
        """Listen for voice command after wake word is detected"""
        try:
            with self.microphone as source:
                # Listen for command with timeout
                audio = self.recognizer.listen(source, timeout=self.config.LISTENING_TIMEOUT)
                
            # Use OpenAI Whisper for transcription
            command_text = self._transcribe_with_whisper(audio)
            
            if command_text:
                logger.info(f"Command received: {command_text}")
                self.command_queue.put(command_text)
            else:
                logger.info("No command detected or transcription failed")
                
        except sr.WaitTimeoutError:
            logger.info("Listening timeout - no command received")
        except Exception as e:
            logger.error(f"Error listening for command: {e}")
            
    def _transcribe_with_whisper(self, audio):
        """Transcribe audio using OpenAI Whisper API"""
        try:
            # Convert audio to wav format for Whisper
            wav_data = audio.get_wav_data()
            
            # Save temporarily and transcribe
            temp_file = "temp_audio.wav"
            with open(temp_file, "wb") as f:
                f.write(wav_data)
                
            with open(temp_file, "rb") as audio_file:
                transcript = self.openai_client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )
                
            # Clean up temp file
            import os
            os.remove(temp_file)
            
            return transcript.text.strip()
            
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            return None
            
    def _process_commands(self):
        """Process commands from the queue"""
        while self.is_listening:
            try:
                if not self.command_queue.empty():
                    command = self.command_queue.get()
                    self._execute_command(command)
                time.sleep(0.1)
            except Exception as e:
                logger.error(f"Error processing command: {e}")
                
    def _execute_command(self, command):
        """Execute the voice command"""
        try:
            # Parse and execute command
            result = self.task_handler.handle_command(command)
            logger.info(f"Command executed: {result}")
            
        except Exception as e:
            logger.error(f"Error executing command: {e}")
            
    def manual_command(self, command_text):
        """Manually add a command (for testing or web interface)"""
        self.command_queue.put(command_text)

if __name__ == "__main__":
    agent = VoiceAgent()
    agent.start_listening()
    
    try:
        # Keep the main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        agent.stop_listening()
        print("Voice Agent stopped.")