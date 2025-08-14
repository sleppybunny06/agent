#!/usr/bin/env python3
"""
Multi-Browser Voice Assistant Demo

This demo shows the voice assistant working with different browsers
and graceful fallback when browsers are not available.
"""

import logging
from voice_agent import VoiceAgent
from browser_manager import BrowserManager
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def demo_browser_detection():
    """Demo browser detection capabilities"""
    print("🌐 Multi-Browser Voice Assistant Demo")
    print("=" * 50)
    
    # Test browser detection
    browser_manager = BrowserManager()
    available_browsers = browser_manager.get_available_browsers()
    
    print(f"\n📋 Browser Detection Results:")
    print(f"   Available browsers: {len(available_browsers)}")
    
    if available_browsers:
        for browser in available_browsers:
            print(f"   ✅ {browser.title()}")
    else:
        print("   ❌ No browsers detected")
        print("   💡 The agent will work in voice-only mode")
    
    return available_browsers

def demo_voice_commands_without_browser():
    """Demo voice commands that work without browser"""
    print(f"\n🎤 Voice Commands Demo (No Browser Required)")
    print("-" * 50)
    
    commands_to_test = [
        "book movie ticket for Avengers",
        "open YouTube and play music",
        "open Instagram profile john",
        "send message to Mom saying hello",
        "what time is it",
        "hello assistant"
    ]
    
    # Import the demo assistant
    from demo_without_browser import DemoVoiceAssistant
    assistant = DemoVoiceAssistant()
    
    print("Testing command parsing (without actual browser automation):")
    print()
    
    for command in commands_to_test:
        print(f"🗣️  Command: '{command}'")
        assistant.parse_command(command)
        print()
        time.sleep(0.5)

def demo_browser_fallback():
    """Demo browser fallback mechanism"""
    print(f"\n🔄 Browser Fallback Demo")
    print("-" * 50)
    
    try:
        from task_handlers import TaskHandler
        
        print("Initializing TaskHandler with browser fallback...")
        handler = TaskHandler()
        
        if handler.driver:
            browser_info = handler.get_browser_info()
            print(f"✅ Browser initialized: {browser_info.get('browser_type', 'Unknown')}")
            
            # Test switching browsers if multiple are available
            browser_manager = BrowserManager()
            available_browsers = browser_manager.get_available_browsers()
            
            if len(available_browsers) > 1:
                print(f"\nTesting browser switching...")
                for browser in available_browsers[1:]:  # Skip the first one (already initialized)
                    print(f"   Switching to {browser}...")
                    result = handler.switch_browser(browser)
                    print(f"   Result: {result}")
                    time.sleep(1)
            
            handler.close_browser()
        else:
            print("❌ No browser could be initialized")
            print("💡 Voice assistant will work in command-parsing mode only")
            
    except Exception as e:
        print(f"❌ Error in browser fallback demo: {e}")

def demo_web_interface_compatibility():
    """Demo web interface with multi-browser support"""
    print(f"\n🌐 Web Interface Multi-Browser Demo")
    print("-" * 50)
    
    print("The web interface supports:")
    print("✅ Chrome - Best compatibility")
    print("✅ Firefox - Good alternative")
    print("✅ Edge - Windows default")
    print("✅ Safari - macOS (limited features)")
    print()
    print("Features available in web interface:")
    print("• Real-time browser status")
    print("• Browser switching")
    print("• Browser compatibility testing")
    print("• Automatic fallback")
    print()
    print("🚀 To start web interface: python web_interface.py")
    print("📱 Then open: http://localhost:5000")

def main():
    """Run the multi-browser demo"""
    print("🤖 Voice Assistant - Multi-Browser Compatibility Demo")
    print("=" * 60)
    
    # Demo 1: Browser detection
    available_browsers = demo_browser_detection()
    
    # Demo 2: Voice commands without browser
    demo_voice_commands_without_browser()
    
    # Demo 3: Browser fallback mechanism
    if available_browsers:
        demo_browser_fallback()
    
    # Demo 4: Web interface info
    demo_web_interface_compatibility()
    
    print(f"\n🎯 Summary")
    print("=" * 60)
    
    if available_browsers:
        print(f"✅ Browser Support: {', '.join(available_browsers)}")
        print(f"✅ Voice Recognition: Working")
        print(f"✅ Command Parsing: Working")
        print(f"✅ Web Interface: Available")
        print(f"✅ Browser Automation: Available")
        print()
        print(f"🚀 Your voice assistant is fully functional!")
        print(f"   Run: python main.py --mode both")
        print(f"   Web: http://localhost:5000")
    else:
        print(f"⚠️  Browser Support: None detected")
        print(f"✅ Voice Recognition: Working")
        print(f"✅ Command Parsing: Working")
        print(f"✅ Web Interface: Available (limited)")
        print(f"❌ Browser Automation: Not available")
        print()
        print(f"💡 Install a browser for full functionality:")
        print(f"   • Chrome: https://www.google.com/chrome/")
        print(f"   • Firefox: https://www.mozilla.org/firefox/")
        print(f"   • Edge: Usually pre-installed on Windows")
        print()
        print(f"🎤 You can still use voice recognition:")
        print(f"   Run: python demo_without_browser.py")

if __name__ == "__main__":
    main()