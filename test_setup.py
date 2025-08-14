#!/usr/bin/env python3
"""
Test Setup Script for Voice Assistant Agent

This script helps you test if all components are working correctly.
"""

import sys
import os
import importlib.util

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    required_modules = [
        'speech_recognition',
        'openai', 
        'selenium',
        'flask',
        'requests',
        'dotenv'
    ]
    
    failed_imports = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            failed_imports.append(module)
    
    return len(failed_imports) == 0

def test_config():
    """Test configuration loading"""
    print("\nTesting configuration...")
    
    try:
        from config import Config
        config = Config()
        
        print(f"✅ Config loaded")
        print(f"   Wake word: {config.WAKE_WORD}")
        print(f"   Language: {config.VOICE_RECOGNITION_LANGUAGE}")
        
        # Check API keys
        if config.OPENAI_API_KEY and config.OPENAI_API_KEY != 'your_openai_api_key_here':
            print("✅ OpenAI API key configured")
        else:
            print("⚠️  OpenAI API key not configured")
            
        return True
        
    except Exception as e:
        print(f"❌ Config error: {e}")
        return False

def test_microphone():
    """Test microphone access"""
    print("\nTesting microphone...")
    
    try:
        import speech_recognition as sr
        
        r = sr.Recognizer()
        mic = sr.Microphone()
        
        print("✅ Microphone initialized")
        
        # Test ambient noise adjustment
        with mic as source:
            r.adjust_for_ambient_noise(source, duration=1)
        
        print("✅ Ambient noise adjustment successful")
        return True
        
    except Exception as e:
        print(f"❌ Microphone error: {e}")
        print("   Make sure you have a working microphone connected")
        return False

def test_browser():
    """Test browser automation setup"""
    print("\nTesting browser setup...")
    
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium.webdriver.chrome.options import Options
        
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Run in background for test
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Test basic navigation
        driver.get("https://www.google.com")
        title = driver.title
        driver.quit()
        
        print("✅ Browser automation working")
        print(f"   Test page title: {title}")
        return True
        
    except Exception as e:
        print(f"❌ Browser error: {e}")
        print("   Make sure Chrome browser is installed")
        return False

def test_voice_agent():
    """Test voice agent initialization"""
    print("\nTesting voice agent...")
    
    try:
        from voice_agent import VoiceAgent
        
        # Just test initialization, don't start listening
        agent = VoiceAgent()
        print("✅ Voice agent initialized")
        
        # Test task handler
        from task_handlers import TaskHandler
        handler = TaskHandler()
        print("✅ Task handler initialized")
        
        # Clean up
        if hasattr(handler, 'close_browser'):
            handler.close_browser()
            
        return True
        
    except Exception as e:
        print(f"❌ Voice agent error: {e}")
        return False

def test_web_interface():
    """Test web interface"""
    print("\nTesting web interface...")
    
    try:
        from web_interface import app
        
        # Test app creation
        with app.test_client() as client:
            response = client.get('/')
            if response.status_code == 200:
                print("✅ Web interface working")
                return True
            else:
                print(f"❌ Web interface returned status {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Web interface error: {e}")
        return False

def main():
    """Run all tests"""
    print("🤖 Voice Assistant Agent - Setup Test")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("Configuration Test", test_config),
        ("Microphone Test", test_microphone),
        ("Browser Test", test_browser),
        ("Voice Agent Test", test_voice_agent),
        ("Web Interface Test", test_web_interface)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 30)
        
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ Unexpected error in {test_name}: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your setup is ready.")
        print("\nNext steps:")
        print("1. Add your OpenAI API key to .env file")
        print("2. Run: python main.py --mode both")
        print("3. Open http://localhost:5000 in your browser")
    else:
        print("⚠️  Some tests failed. Please fix the issues above.")
        print("\nCommon solutions:")
        print("- Install missing packages: pip install -r requirements.txt")
        print("- Install Chrome browser")
        print("- Check microphone permissions")
        print("- Add API keys to .env file")

if __name__ == "__main__":
    main()