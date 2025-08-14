#!/usr/bin/env python3
"""
Browser Compatibility Test Script

This script tests all available browsers and shows which ones work
with the voice assistant agent.
"""

import logging
from browser_manager import BrowserManager
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_browser_availability():
    """Test which browsers are available on the system"""
    print("🌐 Browser Compatibility Test")
    print("=" * 50)
    
    browser_manager = BrowserManager()
    available_browsers = browser_manager.get_available_browsers()
    
    print(f"\n📋 Available Browsers: {len(available_browsers)}")
    print("-" * 30)
    
    if not available_browsers:
        print("❌ No supported browsers found!")
        print("\n💡 Please install one of the following:")
        print("   • Google Chrome: https://www.google.com/chrome/")
        print("   • Mozilla Firefox: https://www.mozilla.org/firefox/")
        print("   • Microsoft Edge: https://www.microsoft.com/edge/")
        return []
    
    for browser in available_browsers:
        print(f"✅ {browser.title()}")
    
    return available_browsers

def test_browser_initialization(browser_type):
    """Test initializing a specific browser"""
    print(f"\n🧪 Testing {browser_type.title()} Browser")
    print("-" * 30)
    
    browser_manager = BrowserManager()
    
    try:
        print(f"   Initializing {browser_type}...")
        browser_manager.setup_browser(preferred_browser=browser_type, headless=True)
        
        driver = browser_manager.get_driver()
        if driver:
            print(f"   ✅ {browser_type.title()} initialized successfully")
            
            # Test basic navigation
            print(f"   Testing navigation...")
            driver.get("https://www.google.com")
            
            title = driver.title
            print(f"   ✅ Navigation successful - Page title: {title}")
            
            # Get browser info
            browser_info = browser_manager.get_browser_info()
            print(f"   📊 Browser Info:")
            print(f"      Version: {browser_info.get('browser_version', 'Unknown')}")
            print(f"      Platform: {browser_info.get('platform', 'Unknown')}")
            
            browser_manager.close_browser()
            return True
            
        else:
            print(f"   ❌ Failed to initialize {browser_type}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error testing {browser_type}: {e}")
        try:
            browser_manager.close_browser()
        except:
            pass
        return False

def test_all_browsers():
    """Test all available browsers"""
    available_browsers = test_browser_availability()
    
    if not available_browsers:
        return
    
    print(f"\n🔄 Testing Browser Initialization")
    print("=" * 50)
    
    working_browsers = []
    failed_browsers = []
    
    for browser in available_browsers:
        if test_browser_initialization(browser):
            working_browsers.append(browser)
        else:
            failed_browsers.append(browser)
        
        time.sleep(1)  # Brief pause between tests
    
    print(f"\n📊 Test Results")
    print("=" * 50)
    print(f"✅ Working Browsers ({len(working_browsers)}): {', '.join(working_browsers)}")
    
    if failed_browsers:
        print(f"❌ Failed Browsers ({len(failed_browsers)}): {', '.join(failed_browsers)}")
    
    if working_browsers:
        print(f"\n🎉 Great! Your voice assistant can use: {', '.join(working_browsers)}")
        print(f"   Recommended order: {', '.join(working_browsers)}")
    else:
        print(f"\n⚠️  No browsers are working properly.")
        print(f"   Please try reinstalling your browsers or check for updates.")

def test_voice_assistant_compatibility():
    """Test voice assistant with browser automation"""
    print(f"\n🤖 Voice Assistant Browser Integration Test")
    print("=" * 50)
    
    try:
        from task_handlers import TaskHandler
        
        print("   Initializing TaskHandler...")
        handler = TaskHandler()
        
        if handler.driver:
            browser_info = handler.get_browser_info()
            print(f"   ✅ Voice Assistant browser integration working!")
            print(f"   Using: {browser_info.get('browser_type', 'Unknown').title()}")
            
            # Test a simple command
            print(f"   Testing YouTube command...")
            result = handler.handle_youtube("open youtube")
            print(f"   Result: {result}")
            
            handler.close_browser()
            return True
        else:
            print(f"   ❌ Voice Assistant browser integration failed")
            return False
            
    except Exception as e:
        print(f"   ❌ Error testing voice assistant integration: {e}")
        return False

def main():
    """Run all browser compatibility tests"""
    print("🚀 Voice Assistant - Browser Compatibility Test Suite")
    print("=" * 60)
    
    # Test browser availability and initialization
    test_all_browsers()
    
    # Test voice assistant integration
    test_voice_assistant_compatibility()
    
    print(f"\n✨ Test Complete!")
    print("=" * 60)
    print("💡 Tips:")
    print("   • If no browsers work, try updating your browser")
    print("   • Chrome usually has the best compatibility")
    print("   • Firefox is a good alternative")
    print("   • Edge works well on Windows")
    print("   • The agent will automatically use the best available browser")

if __name__ == "__main__":
    main()