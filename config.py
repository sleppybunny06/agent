import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    BOOKMYSHOW_API_KEY = os.getenv('BOOKMYSHOW_API_KEY')
    YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
    
    # Voice Recognition Settings
    WAKE_WORD = os.getenv('WAKE_WORD', 'hey assistant')
    LISTENING_TIMEOUT = int(os.getenv('LISTENING_TIMEOUT', 5))
    VOICE_RECOGNITION_LANGUAGE = os.getenv('VOICE_RECOGNITION_LANGUAGE', 'en-US')
    
    # Application Settings
    DEBUG = True
    SECRET_KEY = 'your-secret-key-here'
    
    # Paths
    CHROME_DRIVER_PATH = None  # Will be auto-managed by webdriver-manager
    AUDIO_TEMP_DIR = 'temp_audio'
    
    # Wake word detection
    PORCUPINE_ACCESS_KEY = os.getenv('PORCUPINE_ACCESS_KEY')  # For wake word detection