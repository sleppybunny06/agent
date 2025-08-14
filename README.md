# Voice Assistant Agent

A powerful voice-controlled agent that can help you perform various tasks like booking movie tickets, opening YouTube, Instagram, and sending WhatsApp messages through voice commands.

## Features

- 🎤 **Voice Recognition**: Uses OpenAI Whisper API for accurate speech-to-text
- 🔊 **Wake Word Detection**: Always listening for "hey assistant" wake word
- 🎬 **Movie Booking**: Book tickets on BookMyShow
- 📺 **YouTube Control**: Open YouTube and play videos
- 📱 **Instagram Integration**: Open Instagram profiles
- 💬 **WhatsApp Messaging**: Send messages via WhatsApp Web
- 🌐 **Web Interface**: Beautiful web dashboard for monitoring and manual control
- 🤖 **Automation**: Browser automation using Selenium

## Installation

1. **Clone or download the project**
2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   - Copy `.env` file and add your API keys:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   BOOKMYSHOW_API_KEY=your_bookmyshow_api_key_here
   YOUTUBE_API_KEY=your_youtube_api_key_here
   ```

4. **Install Chrome browser** (required for web automation)

## Usage

### Method 1: Run with Web Interface (Recommended)
```bash
python main.py --mode both
```
Then open http://localhost:5000 in your browser.

### Method 2: Voice-Only Mode
```bash
python main.py --mode voice
```

### Method 3: Web Interface Only
```bash
python main.py --mode web
```

## Voice Commands

### Movie Booking
- "Hey assistant, book movie ticket for Avengers"
- "Hey assistant, book ticket for Spider-Man"

### YouTube
- "Hey assistant, open YouTube"
- "Hey assistant, play music videos on YouTube"
- "Hey assistant, search for comedy movies on YouTube"

### Instagram
- "Hey assistant, open Instagram"
- "Hey assistant, open Instagram profile john"

### WhatsApp
- "Hey assistant, send message to John saying Hello how are you"
- "Hey assistant, message Mom I'll be home late"

## Web Interface Features

- **Real-time Status**: Monitor agent status and queue
- **Manual Commands**: Send commands via text input
- **Activity Log**: View all command executions and results
- **Start/Stop Control**: Control the voice agent remotely

## Configuration

### API Keys Required

1. **OpenAI API Key**: For Whisper speech recognition
   - Get from: https://platform.openai.com/api-keys
   
2. **BookMyShow API** (Optional): For movie booking
   - Contact BookMyShow for API access
   
3. **YouTube API Key** (Optional): For enhanced YouTube features
   - Get from: https://console.developers.google.com/

### Settings

You can modify settings in `config.py`:
- Wake word (default: "hey assistant")
- Listening timeout
- Voice recognition language
- Browser settings

## Architecture

```
voice_agent.py          # Main voice agent with wake word detection
├── wake_word_detector.py   # Wake word detection logic
├── task_handlers.py        # Task execution handlers
├── web_interface.py        # Flask web interface
├── config.py              # Configuration management
└── main.py                # Entry point
```

## Troubleshooting

### Common Issues

1. **Microphone not working**:
   - Check microphone permissions
   - Test with: `python -c "from wake_word_detector import WakeWordDetector; WakeWordDetector().test_microphone()"`

2. **Chrome driver issues**:
   - Chrome will be auto-downloaded by webdriver-manager
   - Ensure Chrome browser is installed

3. **API errors**:
   - Verify API keys in `.env` file
   - Check internet connection

4. **WhatsApp Web not working**:
   - You need to scan QR code on first use
   - Keep WhatsApp Web session active

### Logs

Check the console output for detailed logs. The web interface also shows activity logs.

## Security Notes

- API keys are stored in `.env` file - keep this secure
- WhatsApp Web requires QR code scanning
- Browser automation may trigger security warnings on some sites

## Extending the Agent

To add new tasks:

1. Add command patterns in `task_handlers.py`
2. Implement the handler method
3. Add command recognition in `handle_command()`

Example:
```python
def handle_spotify(self, command):
    # Your Spotify integration code
    pass
```

## Dependencies

- **OpenAI**: Speech recognition via Whisper API
- **SpeechRecognition**: Audio capture and processing
- **Selenium**: Web browser automation
- **Flask**: Web interface framework
- **PyAudio**: Audio input/output

## License

This project is for educational and personal use. Please respect the terms of service of integrated platforms (YouTube, Instagram, WhatsApp, BookMyShow).

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review console logs
3. Ensure all dependencies are installed
4. Verify API keys are correct

---

**Note**: This agent requires active internet connection for speech recognition and web automation features.