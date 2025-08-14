#!/usr/bin/env python3
"""
Demo Voice Assistant - Works without Chrome browser

This demo shows the voice recognition and command parsing capabilities
without requiring browser automation.
"""

import speech_recognition as sr
import time
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DemoVoiceAssistant:
    def __init__(self):
        self.config = Config()
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise
        with self.microphone as source:
            logger.info("Adjusting for ambient noise... Please wait.")
            self.recognizer.adjust_for_ambient_noise(source, duration=2)
            logger.info("Ready!")
    
    def listen_once(self):
        """Listen for a single command"""
        try:
            logger.info("Listening... Speak now!")
            
            with self.microphone as source:
                # Listen for audio
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
            logger.info("Processing speech...")
            
            # Use Google's free speech recognition
            text = self.recognizer.recognize_google(audio)
            logger.info(f"You said: '{text}'")
            
            # Parse the command
            self.parse_command(text)
            
        except sr.WaitTimeoutError:
            logger.info("No speech detected within timeout")
        except sr.UnknownValueError:
            logger.info("Could not understand the speech")
        except sr.RequestError as e:
            logger.error(f"Error with speech recognition service: {e}")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
    
    def parse_command(self, command):
        """Parse and respond to voice commands"""
        command = command.lower().strip()
        
        logger.info(f"Parsing command: {command}")
        
        # Movie booking commands
        if any(keyword in command for keyword in ['book', 'movie', 'ticket']):
            movie_name = self.extract_movie_name(command)
            if movie_name:
                logger.info(f"🎬 Movie booking request detected!")
                logger.info(f"   Movie: {movie_name}")
                logger.info(f"   Action: Would open BookMyShow and search for '{movie_name}'")
            else:
                logger.info("🎬 Movie booking request detected, but no movie name found")
        
        # YouTube commands
        elif any(keyword in command for keyword in ['youtube', 'video', 'play', 'watch']):
            video_query = self.extract_youtube_query(command)
            logger.info(f"📺 YouTube request detected!")
            if video_query:
                logger.info(f"   Search query: {video_query}")
                logger.info(f"   Action: Would open YouTube and search for '{video_query}'")
            else:
                logger.info(f"   Action: Would open YouTube homepage")
        
        # Instagram commands
        elif any(keyword in command for keyword in ['instagram', 'insta']):
            profile = self.extract_instagram_profile(command)
            logger.info(f"📱 Instagram request detected!")
            if profile:
                logger.info(f"   Profile: {profile}")
                logger.info(f"   Action: Would open Instagram profile '{profile}'")
            else:
                logger.info(f"   Action: Would open Instagram homepage")
        
        # WhatsApp commands
        elif any(keyword in command for keyword in ['whatsapp', 'message', 'send', 'text']):
            message_info = self.extract_message_info(command)
            logger.info(f"💬 WhatsApp message request detected!")
            if message_info.get('contact') and message_info.get('message'):
                logger.info(f"   Contact: {message_info['contact']}")
                logger.info(f"   Message: {message_info['message']}")
                logger.info(f"   Action: Would send message to {message_info['contact']}")
            else:
                logger.info(f"   Action: Would open WhatsApp Web")
        
        # General commands
        elif any(keyword in command for keyword in ['hello', 'hi', 'hey']):
            logger.info("👋 Greeting detected! Hello there!")
        
        elif any(keyword in command for keyword in ['time', 'what time']):
            current_time = time.strftime("%I:%M %p")
            logger.info(f"🕐 Time request: It's {current_time}")
        
        elif any(keyword in command for keyword in ['date', 'what date', 'today']):
            current_date = time.strftime("%B %d, %Y")
            logger.info(f"📅 Date request: Today is {current_date}")
        
        else:
            logger.info(f"❓ Command not recognized: '{command}'")
            logger.info("   Try commands like:")
            logger.info("   - 'book movie ticket for Avengers'")
            logger.info("   - 'open YouTube'")
            logger.info("   - 'play music on YouTube'")
            logger.info("   - 'open Instagram'")
            logger.info("   - 'send message to John saying hello'")
    
    def extract_movie_name(self, command):
        """Extract movie name from command"""
        import re
        patterns = [
            r'book.*?(?:ticket.*?for|movie)\s+(.+?)(?:\s+at|\s+in|$)',
            r'movie\s+(.+?)(?:\s+at|\s+in|$)',
            r'watch\s+(.+?)(?:\s+at|\s+in|$)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def extract_youtube_query(self, command):
        """Extract YouTube search query"""
        import re
        # Remove command words
        query = re.sub(r'\b(youtube|open|play|watch|video|search|for|on)\b', '', command, flags=re.IGNORECASE)
        return query.strip() if query.strip() else None
    
    def extract_instagram_profile(self, command):
        """Extract Instagram profile name"""
        import re
        match = re.search(r'(?:open|instagram)\s+(?:profile\s+)?(\w+)', command, re.IGNORECASE)
        return match.group(1) if match else None
    
    def extract_message_info(self, command):
        """Extract WhatsApp message information"""
        import re
        info = {}
        
        # Pattern: "send message to [contact] saying [message]"
        pattern1 = r'(?:send|message)\s+(?:to\s+)?(\w+)\s+(?:saying|that|:)\s+(.+)'
        match1 = re.search(pattern1, command, re.IGNORECASE)
        
        if match1:
            info['contact'] = match1.group(1)
            info['message'] = match1.group(2)
        else:
            # Pattern: "message [contact] [message]"
            pattern2 = r'message\s+(\w+)\s+(.+)'
            match2 = re.search(pattern2, command, re.IGNORECASE)
            if match2:
                info['contact'] = match2.group(1)
                info['message'] = match2.group(2)
        
        return info
    
    def test_microphone(self):
        """Test microphone functionality"""
        logger.info("🎤 Testing microphone...")
        logger.info("Say something in the next 5 seconds:")
        
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=5)
            
            text = self.recognizer.recognize_google(audio)
            logger.info(f"✅ Microphone test successful!")
            logger.info(f"   You said: '{text}'")
            return True
            
        except Exception as e:
            logger.error(f"❌ Microphone test failed: {e}")
            return False

def main():
    print("🤖 Voice Assistant Demo (No Browser Required)")
    print("=" * 60)
    print()
    
    try:
        assistant = DemoVoiceAssistant()
        
        print("Available commands:")
        print("1. 'test microphone' - Test your microphone")
        print("2. 'listen' - Listen for a voice command")
        print("3. 'quit' - Exit the demo")
        print()
        
        while True:
            user_input = input("Enter command (or 'help' for options): ").strip().lower()
            
            if user_input in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            elif user_input in ['help', 'h']:
                print("\nCommands:")
                print("- test microphone: Test your microphone")
                print("- listen: Listen for voice command")
                print("- quit: Exit")
                print("\nVoice command examples:")
                print("- 'book movie ticket for Spider-Man'")
                print("- 'play music videos on YouTube'")
                print("- 'open Instagram profile john'")
                print("- 'send message to Mom saying I love you'")
                print()
            elif user_input in ['test microphone', 'test mic', 'test']:
                assistant.test_microphone()
                print()
            elif user_input in ['listen', 'l']:
                assistant.listen_once()
                print()
            else:
                print("Unknown command. Type 'help' for options.")
                print()
    
    except KeyboardInterrupt:
        print("\n👋 Demo stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()