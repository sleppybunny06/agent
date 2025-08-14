import re
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from browser_manager import BrowserManager
import requests
import time
import json

logger = logging.getLogger(__name__)

class TaskHandler:
    def __init__(self):
        self.browser_manager = BrowserManager()
        self.driver = None
        self.setup_browser()
        
    def setup_browser(self, preferred_browser=None):
        """Setup browser with multi-browser support and automatic fallback"""
        try:
            # Get available browsers
            available_browsers = self.browser_manager.get_available_browsers()
            logger.info(f"Available browsers: {available_browsers}")
            
            if not available_browsers:
                logger.error("No supported browsers found!")
                logger.info("Please install one of the following browsers:")
                logger.info("- Google Chrome: https://www.google.com/chrome/")
                logger.info("- Mozilla Firefox: https://www.mozilla.org/firefox/")
                logger.info("- Microsoft Edge: https://www.microsoft.com/edge/")
                return
            
            # Setup browser with fallback
            self.browser_manager.setup_browser(preferred_browser=preferred_browser)
            self.driver = self.browser_manager.get_driver()
            
            if self.driver:
                browser_info = self.browser_manager.get_browser_info()
                logger.info(f"Successfully initialized browser: {browser_info['browser_type']} v{browser_info['browser_version']}")
            else:
                logger.error("Failed to initialize any browser")
                
        except Exception as e:
            logger.error(f"Error setting up browser: {e}")
            logger.info("Trying to continue without browser automation...")
            self.driver = None
            
    def handle_command(self, command):
        """Main command handler that routes to specific task handlers"""
        command = command.lower().strip()
        
        # Check if browser is available
        if not self.driver:
            logger.warning("Browser not available, attempting to reinitialize...")
            self.setup_browser()
            
            if not self.driver:
                return "Browser automation not available. Please install Chrome, Firefox, or Edge browser."
        
        try:
            # Movie ticket booking
            if any(keyword in command for keyword in ['book', 'movie', 'ticket', 'cinema']):
                return self.handle_movie_booking(command)
                
            # YouTube
            elif any(keyword in command for keyword in ['youtube', 'video', 'watch']):
                return self.handle_youtube(command)
                
            # Instagram
            elif any(keyword in command for keyword in ['instagram', 'insta', 'post', 'story']):
                return self.handle_instagram(command)
                
            # WhatsApp
            elif any(keyword in command for keyword in ['whatsapp', 'message', 'send', 'text']):
                return self.handle_whatsapp(command)
                
            else:
                return f"Command not recognized: {command}"
                
        except Exception as e:
            logger.error(f"Error handling command '{command}': {e}")
            
            # Try to restart browser if there's an issue
            if "no such window" in str(e).lower() or "session" in str(e).lower():
                logger.info("Browser session lost, attempting to restart...")
                try:
                    self.browser_manager.restart_browser()
                    self.driver = self.browser_manager.get_driver()
                    return f"Browser restarted. Please try the command again: {command}"
                except Exception as restart_error:
                    logger.error(f"Failed to restart browser: {restart_error}")
            
            return f"Error executing command: {str(e)}"
            
    def handle_movie_booking(self, command):
        """Handle movie ticket booking commands"""
        try:
            # Extract movie name and other details from command
            movie_info = self.extract_movie_info(command)
            
            if not movie_info.get('movie_name'):
                return "Please specify the movie name for booking"
                
            # Navigate to BookMyShow
            self.driver.get("https://in.bookmyshow.com/")
            time.sleep(3)
            
            # Search for the movie
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "search"))
            )
            search_box.clear()
            search_box.send_keys(movie_info['movie_name'])
            
            # Click search or press enter
            search_box.submit()
            time.sleep(3)
            
            # Click on the first movie result
            movie_results = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='movie-card']")
            if movie_results:
                movie_results[0].click()
                time.sleep(3)
                
                # Look for book tickets button
                book_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Book tickets')]"))
                )
                book_button.click()
                
                return f"Opened booking page for {movie_info['movie_name']}. Please complete the booking manually."
            else:
                return f"Movie '{movie_info['movie_name']}' not found"
                
        except Exception as e:
            logger.error(f"Error booking movie ticket: {e}")
            return f"Error booking movie ticket: {str(e)}"
            
    def handle_youtube(self, command):
        """Handle YouTube commands"""
        try:
            # Extract video search query
            video_query = self.extract_youtube_query(command)
            
            if not video_query:
                # Just open YouTube
                self.driver.get("https://www.youtube.com")
                return "Opened YouTube"
                
            # Search for video on YouTube
            self.driver.get(f"https://www.youtube.com/results?search_query={video_query}")
            time.sleep(3)
            
            # Click on the first video
            if "play" in command or "watch" in command:
                video_links = self.driver.find_elements(By.CSS_SELECTOR, "a#video-title")
                if video_links:
                    video_links[0].click()
                    return f"Playing video: {video_query}"
                    
            return f"Searched for: {video_query} on YouTube"
            
        except Exception as e:
            logger.error(f"Error handling YouTube command: {e}")
            return f"Error with YouTube: {str(e)}"
            
    def handle_instagram(self, command):
        """Handle Instagram commands"""
        try:
            # Open Instagram
            self.driver.get("https://www.instagram.com")
            time.sleep(3)
            
            # Check if user wants to open a specific profile
            profile_match = re.search(r'open\s+(\w+)', command)
            if profile_match:
                username = profile_match.group(1)
                self.driver.get(f"https://www.instagram.com/{username}")
                return f"Opened Instagram profile: {username}"
                
            return "Opened Instagram"
            
        except Exception as e:
            logger.error(f"Error handling Instagram command: {e}")
            return f"Error with Instagram: {str(e)}"
            
    def handle_whatsapp(self, command):
        """Handle WhatsApp messaging commands"""
        try:
            # Extract message details
            message_info = self.extract_message_info(command)
            
            # Open WhatsApp Web
            self.driver.get("https://web.whatsapp.com")
            time.sleep(5)  # Give time for QR code scan
            
            if message_info.get('contact') and message_info.get('message'):
                # Wait for WhatsApp to load
                WebDriverWait(self.driver, 30).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='search']"))
                )
                
                # Search for contact
                search_box = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='search']")
                search_box.click()
                search_box.send_keys(message_info['contact'])
                time.sleep(2)
                
                # Click on the first contact
                contacts = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='cell-frame-container']")
                if contacts:
                    contacts[0].click()
                    time.sleep(2)
                    
                    # Type message
                    message_box = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                    message_box.send_keys(message_info['message'])
                    
                    # Send message
                    send_button = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='send']")
                    send_button.click()
                    
                    return f"Message sent to {message_info['contact']}: {message_info['message']}"
                else:
                    return f"Contact '{message_info['contact']}' not found"
            else:
                return "Opened WhatsApp Web. Please scan QR code if needed."
                
        except Exception as e:
            logger.error(f"Error handling WhatsApp command: {e}")
            return f"Error with WhatsApp: {str(e)}"
            
    def extract_movie_info(self, command):
        """Extract movie information from command"""
        info = {}
        
        # Try to extract movie name (words after "book" or "movie")
        patterns = [
            r'book\s+(?:ticket\s+for\s+)?(.+?)(?:\s+at|\s+in|\s+for|$)',
            r'movie\s+(.+?)(?:\s+at|\s+in|\s+for|$)',
            r'watch\s+(.+?)(?:\s+at|\s+in|\s+for|$)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                info['movie_name'] = match.group(1).strip()
                break
                
        return info
        
    def extract_youtube_query(self, command):
        """Extract YouTube search query from command"""
        # Remove common command words
        query = re.sub(r'\b(youtube|open|play|watch|video|search|for)\b', '', command, flags=re.IGNORECASE)
        return query.strip()
        
    def extract_message_info(self, command):
        """Extract message information from WhatsApp command"""
        info = {}
        
        # Try to extract contact and message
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
        
    def close_browser(self):
        """Close the browser"""
        if self.browser_manager:
            self.browser_manager.close_browser()
            self.driver = None
            
    def get_browser_info(self):
        """Get current browser information"""
        if self.browser_manager:
            return self.browser_manager.get_browser_info()
        return None
        
    def switch_browser(self, browser_type):
        """Switch to a different browser"""
        try:
            self.close_browser()
            self.setup_browser(preferred_browser=browser_type)
            if self.driver:
                return f"Successfully switched to {browser_type}"
            else:
                return f"Failed to switch to {browser_type}"
        except Exception as e:
            return f"Error switching browser: {str(e)}"
            
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.close_browser()