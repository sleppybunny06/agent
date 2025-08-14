#!/usr/bin/env python3
"""
Voice Assistant Agent - Main Entry Point

This is the main entry point for the voice assistant agent.
You can run this to start the agent with different modes:

1. Voice-only mode: python main.py --voice
2. Web interface mode: python main.py --web
3. Both modes: python main.py --both (default)
"""

import argparse
import threading
import time
import logging
from voice_agent import VoiceAgent
from web_interface import app, socketio

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_voice_agent():
    """Run the voice agent in a separate thread"""
    try:
        agent = VoiceAgent()
        agent.start_listening()
        
        logger.info("Voice agent started. Say 'hey assistant' followed by your command.")
        logger.info("Supported commands:")
        logger.info("- 'book movie ticket for [movie name]'")
        logger.info("- 'open youtube' or 'play [video name] on youtube'")
        logger.info("- 'open instagram' or 'open instagram profile [username]'")
        logger.info("- 'send message to [contact] saying [message]'")
        
        # Keep the voice agent running
        while agent.is_listening:
            time.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("Voice agent stopped by user")
        if 'agent' in locals():
            agent.stop_listening()
    except Exception as e:
        logger.error(f"Error in voice agent: {e}")

def run_web_interface():
    """Run the web interface"""
    try:
        logger.info("Starting web interface on http://localhost:5000")
        socketio.run(app, debug=False, host='0.0.0.0', port=5000)
    except Exception as e:
        logger.error(f"Error in web interface: {e}")

def main():
    parser = argparse.ArgumentParser(description='Voice Assistant Agent')
    parser.add_argument('--mode', choices=['voice', 'web', 'both'], default='both',
                       help='Run mode: voice-only, web-only, or both (default: both)')
    
    args = parser.parse_args()
    
    logger.info(f"Starting Voice Assistant Agent in {args.mode} mode")
    
    if args.mode == 'voice':
        run_voice_agent()
    elif args.mode == 'web':
        run_web_interface()
    elif args.mode == 'both':
        # Run both voice agent and web interface
        voice_thread = threading.Thread(target=run_voice_agent)
        voice_thread.daemon = True
        voice_thread.start()
        
        # Run web interface in main thread
        run_web_interface()

if __name__ == "__main__":
    main()