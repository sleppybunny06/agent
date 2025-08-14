#!/usr/bin/env python3
"""
Voice Assistant Setup Assistant

This script helps you set up the voice assistant with multi-browser support
and provides guidance for optimal configuration.
"""

import os
import sys
import platform
import subprocess
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SetupAssistant:
    def __init__(self):
        self.system = platform.system()
        self.setup_complete = False
        
    def welcome(self):
        """Display welcome message"""
        print("🤖 Voice Assistant Setup Assistant")
        print("=" * 50)
        print("This assistant will help you set up your voice-controlled agent")
        print("with multi-browser support and optimal configuration.")
        print()
        
    def check_python_version(self):
        """Check Python version compatibility"""
        print("🐍 Checking Python Version...")
        
        version = sys.version_info
        if version.major == 3 and version.minor >= 8:
            print(f"   ✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
            return True
        else:
            print(f"   ❌ Python {version.major}.{version.minor}.{version.micro} - Requires Python 3.8+")
            print("   Please upgrade Python: https://www.python.org/downloads/")
            return False
    
    def check_dependencies(self):
        """Check if all Python dependencies are installed"""
        print("\n📦 Checking Dependencies...")
        
        required_packages = [
            'openai', 'speechrecognition', 'selenium', 'flask', 
            'requests', 'python-dotenv', 'webdriver-manager'
        ]
        
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package.replace('-', '_'))
                print(f"   ✅ {package}")
            except ImportError:
                print(f"   ❌ {package} - Missing")
                missing_packages.append(package)
        
        if missing_packages:
            print(f"\n💡 To install missing packages:")
            print(f"   pip install {' '.join(missing_packages)}")
            return False
        
        return True
    
    def check_browsers(self):
        """Check available browsers"""
        print("\n🌐 Checking Browser Availability...")
        
        try:
            from browser_manager import BrowserManager
            browser_manager = BrowserManager()
            available_browsers = browser_manager.get_available_browsers()
            
            if available_browsers:
                print(f"   Found {len(available_browsers)} browser(s):")
                for browser in available_browsers:
                    print(f"   ✅ {browser.title()}")
                return True
            else:
                print("   ❌ No supported browsers found")
                self.suggest_browser_installation()
                return False
                
        except Exception as e:
            print(f"   ❌ Error checking browsers: {e}")
            return False
    
    def suggest_browser_installation(self):
        """Suggest browser installation based on OS"""
        print("\n💡 Browser Installation Suggestions:")
        
        if self.system == "Windows":
            print("   🪟 Windows detected:")
            print("   • Chrome: https://www.google.com/chrome/")
            print("   • Firefox: https://www.mozilla.org/firefox/")
            print("   • Edge: Should be pre-installed (check Windows Updates)")
            
        elif self.system == "Darwin":  # macOS
            print("   🍎 macOS detected:")
            print("   • Chrome: https://www.google.com/chrome/")
            print("   • Firefox: https://www.mozilla.org/firefox/")
            print("   • Safari: Pre-installed (limited automation support)")
            
        else:  # Linux
            print("   🐧 Linux detected:")
            print("   • Chrome: sudo apt install google-chrome-stable")
            print("   • Firefox: sudo apt install firefox")
            print("   • Or use your distribution's package manager")
    
    def check_microphone(self):
        """Check microphone availability"""
        print("\n🎤 Checking Microphone...")
        
        try:
            import speech_recognition as sr
            
            recognizer = sr.Recognizer()
            microphone = sr.Microphone()
            
            print("   ✅ Microphone module available")
            
            # Test microphone access
            try:
                with microphone as source:
                    recognizer.adjust_for_ambient_noise(source, duration=1)
                print("   ✅ Microphone access successful")
                return True
                
            except Exception as e:
                print(f"   ⚠️  Microphone access issue: {e}")
                print("   💡 Check microphone permissions in system settings")
                return False
                
        except ImportError:
            print("   ❌ Speech recognition module not available")
            return False
    
    def check_api_keys(self):
        """Check API key configuration"""
        print("\n🔑 Checking API Keys...")
        
        try:
            from config import Config
            config = Config()
            
            has_openai = config.OPENAI_API_KEY and config.OPENAI_API_KEY != 'your_openai_api_key_here'
            
            if has_openai:
                print("   ✅ OpenAI API key configured")
            else:
                print("   ⚠️  OpenAI API key not configured")
                print("   💡 Add your API key to .env file for better voice recognition")
            
            return True
            
        except Exception as e:
            print(f"   ❌ Error checking configuration: {e}")
            return False
    
    def test_voice_recognition(self):
        """Test voice recognition functionality"""
        print("\n🗣️  Testing Voice Recognition...")
        
        try:
            from demo_without_browser import DemoVoiceAssistant
            
            print("   Initializing voice recognition...")
            assistant = DemoVoiceAssistant()
            print("   ✅ Voice recognition initialized successfully")
            
            # Test command parsing
            test_command = "book movie ticket for test movie"
            print(f"   Testing command parsing: '{test_command}'")
            assistant.parse_command(test_command)
            print("   ✅ Command parsing working")
            
            return True
            
        except Exception as e:
            print(f"   ❌ Voice recognition test failed: {e}")
            return False
    
    def test_web_interface(self):
        """Test web interface"""
        print("\n🌐 Testing Web Interface...")
        
        try:
            from web_interface import app
            
            with app.test_client() as client:
                response = client.get('/')
                if response.status_code == 200:
                    print("   ✅ Web interface working")
                    return True
                else:
                    print(f"   ❌ Web interface returned status {response.status_code}")
                    return False
                    
        except Exception as e:
            print(f"   ❌ Web interface test failed: {e}")
            return False
    
    def provide_setup_summary(self, results):
        """Provide setup summary and next steps"""
        print("\n📊 Setup Summary")
        print("=" * 50)
        
        total_checks = len(results)
        passed_checks = sum(results.values())
        
        print(f"✅ Passed: {passed_checks}/{total_checks} checks")
        
        if passed_checks == total_checks:
            print("\n🎉 Perfect! Your voice assistant is fully configured!")
            self.setup_complete = True
        elif passed_checks >= total_checks - 2:
            print("\n✨ Great! Your voice assistant is mostly ready!")
            self.setup_complete = True
        else:
            print("\n⚠️  Some issues need to be resolved for optimal functionality.")
        
        print("\n🚀 Next Steps:")
        
        if results.get('dependencies', False) and results.get('voice_recognition', False):
            print("1. ✅ Core functionality ready")
            
            if not results.get('browsers', False):
                print("2. 🌐 Install a browser for web automation:")
                print("   • Chrome (recommended): https://www.google.com/chrome/")
                print("   • Firefox: https://www.mozilla.org/firefox/")
                
            if not results.get('api_keys', False):
                print("3. 🔑 Add OpenAI API key to .env file for better voice recognition")
                
            print(f"\n🎯 Ready to start:")
            print(f"   • Demo mode: python demo_without_browser.py")
            print(f"   • Web interface: python web_interface.py")
            print(f"   • Full agent: python main.py --mode both")
            
        else:
            print("1. 📦 Install missing dependencies: pip install -r requirements.txt")
            print("2. 🔧 Fix any configuration issues shown above")
            print("3. 🔄 Run this setup assistant again")
    
    def run_setup(self):
        """Run the complete setup process"""
        self.welcome()
        
        results = {
            'python_version': self.check_python_version(),
            'dependencies': self.check_dependencies(),
            'browsers': self.check_browsers(),
            'microphone': self.check_microphone(),
            'api_keys': self.check_api_keys(),
            'voice_recognition': self.test_voice_recognition(),
            'web_interface': self.test_web_interface()
        }
        
        self.provide_setup_summary(results)
        
        return self.setup_complete

def main():
    """Main setup function"""
    assistant = SetupAssistant()
    
    try:
        setup_successful = assistant.run_setup()
        
        if setup_successful:
            print("\n🎊 Setup completed successfully!")
            
            # Ask user what they want to do next
            print("\nWhat would you like to do next?")
            print("1. Test voice recognition (demo_without_browser.py)")
            print("2. Start web interface (web_interface.py)")
            print("3. Start full voice agent (main.py)")
            print("4. Exit")
            
            choice = input("\nEnter your choice (1-4): ").strip()
            
            if choice == "1":
                os.system("python demo_without_browser.py")
            elif choice == "2":
                print("Starting web interface...")
                print("Open http://localhost:5000 in your browser")
                os.system("python web_interface.py")
            elif choice == "3":
                print("Starting full voice agent...")
                os.system("python main.py --mode both")
            else:
                print("👋 Setup complete! You can run the agent anytime.")
        else:
            print("\n⚠️  Please resolve the issues above and run setup again.")
            
    except KeyboardInterrupt:
        print("\n\n👋 Setup cancelled by user.")
    except Exception as e:
        print(f"\n❌ Setup error: {e}")

if __name__ == "__main__":
    main()