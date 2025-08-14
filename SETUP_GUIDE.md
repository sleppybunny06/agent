# Voice Assistant Agent - Setup Guide

## Quick Start (Demo Mode)

If you want to test the voice recognition immediately without browser automation:

```bash
python demo_without_browser.py
```

This demo will show you how the voice recognition and command parsing works without requiring Chrome browser.

## Full Setup Instructions

### 1. Install Python Dependencies ✅

```bash
pip install -r requirements.txt
```

**Status**: ✅ **COMPLETED** - All Python packages are installed.

### 2. Install Chrome Browser ⚠️

**Status**: ⚠️ **REQUIRED** - Chrome browser is needed for web automation.

**Windows Installation:**
1. Download Chrome from: https://www.google.com/chrome/
2. Install Chrome browser
3. Restart your computer after installation

**Alternative browsers:**
- The system will automatically download the correct ChromeDriver
- Make sure Chrome is installed in the default location

### 3. Configure API Keys 🔑

**Status**: ⚠️ **OPTIONAL** - Required for full functionality.

Edit the `.env` file and add your API keys:

```env
# Required for voice recognition (Whisper API)
OPENAI_API_KEY=your_openai_api_key_here

# Optional - for enhanced features
BOOKMYSHOW_API_KEY=your_bookmyshow_api_key_here
YOUTUBE_API_KEY=your_youtube_api_key_here
```

**Getting API Keys:**

1. **OpenAI API Key** (Recommended):
   - Go to: https://platform.openai.com/api-keys
   - Create account and generate API key
   - Add credits to your account ($5-10 is plenty for testing)
   - **Note**: Without this, the system will use Google's free speech recognition

2. **YouTube API Key** (Optional):
   - Go to: https://console.developers.google.com/
   - Create project and enable YouTube Data API v3
   - Generate API key

3. **BookMyShow API** (Optional):
   - Contact BookMyShow for API access
   - **Note**: Without this, basic web scraping will be used

### 4. Test Your Setup

Run the setup test:

```bash
python test_setup.py
```

**Current Status:**
- ✅ Python packages installed
- ✅ Microphone working
- ✅ Voice recognition working
- ✅ Web interface working
- ⚠️ Chrome browser needed
- ⚠️ API keys optional

## Running the Assistant

### Option 1: Demo Mode (No Browser Required)
```bash
python demo_without_browser.py
```
- Tests voice recognition
- Shows command parsing
- No web automation

### Option 2: Web Interface + Voice (Recommended)
```bash
python main.py --mode both
```
Then open: http://localhost:5000

### Option 3: Voice Only
```bash
python main.py --mode voice
```

### Option 4: Web Interface Only
```bash
python main.py --mode web
```

## Troubleshooting

### Chrome Browser Issues
**Problem**: "cannot find Chrome binary"
**Solution**: 
1. Install Chrome browser from https://www.google.com/chrome/
2. Restart your computer
3. Run the test again

### Microphone Issues
**Problem**: Microphone not working
**Solution**:
1. Check Windows microphone permissions
2. Test with: `python demo_without_browser.py`
3. Make sure microphone is not used by other applications

### API Key Issues
**Problem**: Voice recognition not working
**Solution**:
1. Add OpenAI API key to `.env` file
2. Or use the demo mode which uses Google's free service
3. Check your OpenAI account has credits

### Permission Issues
**Problem**: "Access denied" or permission errors
**Solution**:
1. Run PowerShell as Administrator
2. Or install packages with `--user` flag: `pip install --user -r requirements.txt`

## Features Status

| Feature | Status | Requirements |
|---------|--------|--------------|
| Voice Recognition | ✅ Working | Microphone |
| Wake Word Detection | ✅ Working | Microphone |
| Command Parsing | ✅ Working | None |
| Web Interface | ✅ Working | None |
| YouTube Automation | ⚠️ Needs Chrome | Chrome Browser |
| Instagram Automation | ⚠️ Needs Chrome | Chrome Browser |
| WhatsApp Automation | ⚠️ Needs Chrome | Chrome Browser |
| Movie Booking | ⚠️ Needs Chrome | Chrome Browser |

## Next Steps

1. **Install Chrome Browser** - This will enable all web automation features
2. **Add OpenAI API Key** - This will improve voice recognition accuracy
3. **Test with Demo** - Run `python demo_without_browser.py` to test voice recognition
4. **Run Full System** - After Chrome is installed, run `python main.py --mode both`

## Support

If you encounter issues:

1. **Check the logs** - The console will show detailed error messages
2. **Run the test script** - `python test_setup.py` will diagnose issues
3. **Try demo mode first** - `python demo_without_browser.py` works without Chrome
4. **Check requirements** - Make sure all dependencies are installed

## Security Notes

- Keep your `.env` file secure (contains API keys)
- The assistant will ask for microphone permissions
- WhatsApp Web requires QR code scanning on first use
- Browser automation may trigger security warnings on some sites

---

**Current Status**: 🟡 **Partially Ready**
- Voice recognition: ✅ Working
- Command parsing: ✅ Working  
- Web interface: ✅ Working
- Browser automation: ⚠️ Needs Chrome installation

**To complete setup**: Install Chrome browser and optionally add API keys.