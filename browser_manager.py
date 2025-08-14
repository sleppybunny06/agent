import logging
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager
import os
import platform

logger = logging.getLogger(__name__)

class BrowserManager:
    """
    Universal browser manager that supports Chrome, Firefox, Edge, and Safari
    with automatic fallback to available browsers
    """
    
    def __init__(self):
        self.driver = None
        self.browser_type = None
        self.supported_browsers = ['chrome', 'firefox', 'edge', 'safari']
        
    def get_available_browsers(self):
        """Check which browsers are available on the system"""
        available = []
        
        # Check Chrome
        if self._is_chrome_available():
            available.append('chrome')
            
        # Check Firefox
        if self._is_firefox_available():
            available.append('firefox')
            
        # Check Edge
        if self._is_edge_available():
            available.append('edge')
            
        # Check Safari (macOS only)
        if platform.system() == 'Darwin' and self._is_safari_available():
            available.append('safari')
            
        return available
    
    def _is_chrome_available(self):
        """Check if Chrome browser is installed"""
        try:
            if platform.system() == 'Windows':
                chrome_paths = [
                    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                    os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe")
                ]
                return any(os.path.exists(path) for path in chrome_paths)
            elif platform.system() == 'Darwin':  # macOS
                return os.path.exists('/Applications/Google Chrome.app')
            else:  # Linux
                return os.system('which google-chrome > /dev/null 2>&1') == 0
        except:
            return False
    
    def _is_firefox_available(self):
        """Check if Firefox browser is installed"""
        try:
            if platform.system() == 'Windows':
                firefox_paths = [
                    r"C:\Program Files\Mozilla Firefox\firefox.exe",
                    r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe"
                ]
                return any(os.path.exists(path) for path in firefox_paths)
            elif platform.system() == 'Darwin':  # macOS
                return os.path.exists('/Applications/Firefox.app')
            else:  # Linux
                return os.system('which firefox > /dev/null 2>&1') == 0
        except:
            return False
    
    def _is_edge_available(self):
        """Check if Edge browser is installed"""
        try:
            if platform.system() == 'Windows':
                edge_paths = [
                    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
                ]
                return any(os.path.exists(path) for path in edge_paths)
            elif platform.system() == 'Darwin':  # macOS
                return os.path.exists('/Applications/Microsoft Edge.app')
            else:  # Linux
                return os.system('which microsoft-edge > /dev/null 2>&1') == 0
        except:
            return False
    
    def _is_safari_available(self):
        """Check if Safari browser is available (macOS only)"""
        try:
            return platform.system() == 'Darwin' and os.path.exists('/Applications/Safari.app')
        except:
            return False
    
    def setup_browser(self, preferred_browser=None, headless=False):
        """
        Setup browser with automatic fallback
        
        Args:
            preferred_browser: Preferred browser ('chrome', 'firefox', 'edge', 'safari')
            headless: Run browser in headless mode
        """
        available_browsers = self.get_available_browsers()
        
        if not available_browsers:
            raise Exception("No supported browsers found. Please install Chrome, Firefox, or Edge.")
        
        logger.info(f"Available browsers: {available_browsers}")
        
        # Determine which browser to use
        browser_to_use = None
        
        if preferred_browser and preferred_browser in available_browsers:
            browser_to_use = preferred_browser
        else:
            # Use first available browser in order of preference
            browser_priority = ['chrome', 'firefox', 'edge', 'safari']
            for browser in browser_priority:
                if browser in available_browsers:
                    browser_to_use = browser
                    break
        
        if not browser_to_use:
            raise Exception("No suitable browser found")
        
        logger.info(f"Using browser: {browser_to_use}")
        
        # Setup the selected browser
        try:
            if browser_to_use == 'chrome':
                self.driver = self._setup_chrome(headless)
            elif browser_to_use == 'firefox':
                self.driver = self._setup_firefox(headless)
            elif browser_to_use == 'edge':
                self.driver = self._setup_edge(headless)
            elif browser_to_use == 'safari':
                self.driver = self._setup_safari(headless)
            
            self.browser_type = browser_to_use
            logger.info(f"Successfully initialized {browser_to_use} browser")
            
        except Exception as e:
            logger.error(f"Failed to setup {browser_to_use}: {e}")
            
            # Try fallback browsers
            for fallback_browser in available_browsers:
                if fallback_browser != browser_to_use:
                    try:
                        logger.info(f"Trying fallback browser: {fallback_browser}")
                        if fallback_browser == 'chrome':
                            self.driver = self._setup_chrome(headless)
                        elif fallback_browser == 'firefox':
                            self.driver = self._setup_firefox(headless)
                        elif fallback_browser == 'edge':
                            self.driver = self._setup_edge(headless)
                        elif fallback_browser == 'safari':
                            self.driver = self._setup_safari(headless)
                        
                        self.browser_type = fallback_browser
                        logger.info(f"Successfully initialized fallback browser: {fallback_browser}")
                        break
                        
                    except Exception as fallback_error:
                        logger.error(f"Fallback browser {fallback_browser} also failed: {fallback_error}")
                        continue
            
            if not self.driver:
                raise Exception("All browser initialization attempts failed")
    
    def _setup_chrome(self, headless=False):
        """Setup Chrome browser"""
        options = ChromeOptions()
        
        if headless:
            options.add_argument("--headless")
        
        # Common Chrome options for automation
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-web-security")
        options.add_argument("--allow-running-insecure-content")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # User agent to avoid detection
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        service = ChromeService(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        # Execute script to avoid detection
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return driver
    
    def _setup_firefox(self, headless=False):
        """Setup Firefox browser"""
        options = FirefoxOptions()
        
        if headless:
            options.add_argument("--headless")
        
        # Firefox preferences for automation
        options.set_preference("dom.webdriver.enabled", False)
        options.set_preference("useAutomationExtension", False)
        options.set_preference("general.useragent.override", 
                             "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0")
        
        service = FirefoxService(GeckoDriverManager().install())
        driver = webdriver.Firefox(service=service, options=options)
        
        return driver
    
    def _setup_edge(self, headless=False):
        """Setup Edge browser"""
        options = EdgeOptions()
        
        if headless:
            options.add_argument("--headless")
        
        # Edge options similar to Chrome
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-extensions")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        service = EdgeService(EdgeChromiumDriverManager().install())
        driver = webdriver.Edge(service=service, options=options)
        
        # Execute script to avoid detection
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return driver
    
    def _setup_safari(self, headless=False):
        """Setup Safari browser (macOS only)"""
        if platform.system() != 'Darwin':
            raise Exception("Safari is only available on macOS")
        
        # Note: Safari doesn't support headless mode
        if headless:
            logger.warning("Safari doesn't support headless mode, running in normal mode")
        
        # Safari driver comes built-in with macOS, no need for webdriver manager
        driver = webdriver.Safari()
        
        return driver
    
    def get_driver(self):
        """Get the current driver instance"""
        return self.driver
    
    def get_browser_type(self):
        """Get the current browser type"""
        return self.browser_type
    
    def close_browser(self):
        """Close the browser"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info(f"Closed {self.browser_type} browser")
            except Exception as e:
                logger.error(f"Error closing browser: {e}")
            finally:
                self.driver = None
                self.browser_type = None
    
    def restart_browser(self, headless=False):
        """Restart the browser with same settings"""
        current_browser = self.browser_type
        self.close_browser()
        self.setup_browser(preferred_browser=current_browser, headless=headless)
    
    def is_browser_alive(self):
        """Check if browser is still running"""
        try:
            if self.driver:
                # Try to get current URL to check if browser is responsive
                self.driver.current_url
                return True
        except:
            pass
        return False
    
    def get_browser_info(self):
        """Get information about current browser"""
        if not self.driver:
            return None
        
        try:
            return {
                'browser_type': self.browser_type,
                'browser_name': self.driver.capabilities.get('browserName', 'Unknown'),
                'browser_version': self.driver.capabilities.get('browserVersion', 'Unknown'),
                'platform': self.driver.capabilities.get('platformName', 'Unknown'),
                'current_url': self.driver.current_url if self.is_browser_alive() else 'Not available'
            }
        except Exception as e:
            logger.error(f"Error getting browser info: {e}")
            return {'error': str(e)}

    def __del__(self):
        """Cleanup when object is destroyed"""
        self.close_browser()