#!/usr/bin/env python3
"""
Deployment Script for Public Voice Assistant

This script helps deploy the voice assistant as a public web service
with proper production configurations.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PublicDeployment:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.requirements_file = self.project_root / 'requirements_public.txt'
        
    def check_requirements(self):
        """Check if all requirements are installed"""
        logger.info("Checking requirements...")
        
        try:
            result = subprocess.run([
                sys.executable, '-m', 'pip', 'install', '-r', str(self.requirements_file)
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("✅ All requirements installed successfully")
                return True
            else:
                logger.error(f"❌ Failed to install requirements: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error installing requirements: {e}")
            return False
    
    def setup_environment(self):
        """Setup environment variables"""
        logger.info("Setting up environment...")
        
        env_file = self.project_root / '.env'
        
        if not env_file.exists():
            logger.info("Creating .env file...")
            with open(env_file, 'w') as f:
                f.write("""# Production Environment Variables
FLASK_ENV=production
SECRET_KEY=your-secret-key-change-this-in-production
PORT=8000

# Optional API Keys (for enhanced features)
OPENAI_API_KEY=your_openai_api_key_here
YOUTUBE_API_KEY=your_youtube_api_key_here
BOOKMYSHOW_API_KEY=your_bookmyshow_api_key_here

# Security Settings
SESSION_COOKIE_SECURE=false
CORS_ORIGINS=*

# Rate Limiting
RATELIMIT_DEFAULT=100 per hour
""")
            logger.info("✅ Created .env file - please update with your settings")
        else:
            logger.info("✅ .env file already exists")
    
    def test_application(self):
        """Test the application before deployment"""
        logger.info("Testing application...")
        
        try:
            # Import and test basic functionality
            from public_web_app import app, public_assistant
            
            with app.test_client() as client:
                # Test landing page
                response = client.get('/')
                if response.status_code == 200:
                    logger.info("✅ Landing page working")
                else:
                    logger.error(f"❌ Landing page failed: {response.status_code}")
                    return False
                
                # Test chat interface
                response = client.get('/chat')
                if response.status_code == 200:
                    logger.info("✅ Chat interface working")
                else:
                    logger.error(f"❌ Chat interface failed: {response.status_code}")
                    return False
                
                # Test API endpoints
                response = client.get('/api/examples')
                if response.status_code == 200:
                    logger.info("✅ API endpoints working")
                else:
                    logger.error(f"❌ API endpoints failed: {response.status_code}")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Application test failed: {e}")
            return False
    
    def create_startup_script(self):
        """Create startup script for production"""
        logger.info("Creating startup script...")
        
        startup_script = self.project_root / 'start_public.py'
        
        with open(startup_script, 'w') as f:
            f.write("""#!/usr/bin/env python3
\"\"\"
Production Startup Script for Public Voice Assistant
\"\"\"

import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set environment
os.environ.setdefault('FLASK_ENV', 'production')

# Import and run the application
from public_web_app import app, socketio
from production_config import get_config

if __name__ == '__main__':
    config = get_config()
    
    print("🚀 Starting Public Voice Assistant")
    print("=" * 50)
    print(f"🌐 URL: http://{config.HOST}:{config.PORT}")
    print(f"🔧 Environment: {os.environ.get('FLASK_ENV', 'development')}")
    print(f"🤖 Features: Chat Interface, Voice Commands, Browser Automation")
    print("=" * 50)
    
    # Configure Flask app
    app.config.from_object(config)
    
    # Start the application
    socketio.run(
        app,
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG
    )
""")
        
        # Make executable
        os.chmod(startup_script, 0o755)
        logger.info("✅ Created startup script: start_public.py")
    
    def create_docker_files(self):
        """Create Docker files for containerized deployment"""
        logger.info("Creating Docker files...")
        
        # Dockerfile
        dockerfile = self.project_root / 'Dockerfile'
        with open(dockerfile, 'w') as f:
            f.write("""FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    wget \\
    gnupg \\
    unzip \\
    curl \\
    && rm -rf /var/lib/apt/lists/*

# Install Chrome browser
RUN wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - \\
    && echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list \\
    && apt-get update \\
    && apt-get install -y google-chrome-stable \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements_public.txt .
RUN pip install --no-cache-dir -r requirements_public.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:8000/ || exit 1

# Start application
CMD ["python", "start_public.py"]
""")
        
        # Docker Compose
        docker_compose = self.project_root / 'docker-compose.yml'
        with open(docker_compose, 'w') as f:
            f.write("""version: '3.8'

services:
  voice-assistant:
    build: .
    ports:
      - "8000:8000"
    environment:
      - FLASK_ENV=production
      - PORT=8000
    volumes:
      - ./.env:/app/.env:ro
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  # Optional: Add nginx reverse proxy
  # nginx:
  #   image: nginx:alpine
  #   ports:
  #     - "80:80"
  #     - "443:443"
  #   volumes:
  #     - ./nginx.conf:/etc/nginx/nginx.conf:ro
  #   depends_on:
  #     - voice-assistant
  #   restart: unless-stopped
""")
        
        logger.info("✅ Created Docker files")
    
    def create_systemd_service(self):
        """Create systemd service file for Linux deployment"""
        logger.info("Creating systemd service file...")
        
        service_file = self.project_root / 'voice-assistant.service'
        
        with open(service_file, 'w') as f:
            f.write(f"""[Unit]
Description=AI Voice Assistant Public Web Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory={self.project_root}
Environment=PATH={sys.executable}
ExecStart={sys.executable} start_public.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
""")
        
        logger.info("✅ Created systemd service file")
        logger.info("To install: sudo cp voice-assistant.service /etc/systemd/system/")
        logger.info("To enable: sudo systemctl enable voice-assistant")
        logger.info("To start: sudo systemctl start voice-assistant")
    
    def deploy(self):
        """Run full deployment process"""
        logger.info("🚀 Starting Public Voice Assistant Deployment")
        logger.info("=" * 60)
        
        steps = [
            ("Installing requirements", self.check_requirements),
            ("Setting up environment", self.setup_environment),
            ("Testing application", self.test_application),
            ("Creating startup script", self.create_startup_script),
            ("Creating Docker files", self.create_docker_files),
            ("Creating systemd service", self.create_systemd_service),
        ]
        
        for step_name, step_func in steps:
            logger.info(f"\n📋 {step_name}...")
            try:
                if not step_func():
                    logger.error(f"❌ {step_name} failed!")
                    return False
            except Exception as e:
                logger.error(f"❌ {step_name} failed: {e}")
                return False
        
        logger.info("\n🎉 Deployment completed successfully!")
        logger.info("=" * 60)
        logger.info("📋 Next Steps:")
        logger.info("1. Update .env file with your API keys")
        logger.info("2. Run: python start_public.py")
        logger.info("3. Open: http://localhost:8000")
        logger.info("4. For production: Use Docker or systemd service")
        logger.info("=" * 60)
        
        return True

def main():
    """Main deployment function"""
    deployment = PublicDeployment()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'test':
            deployment.test_application()
        elif command == 'docker':
            deployment.create_docker_files()
        elif command == 'systemd':
            deployment.create_systemd_service()
        else:
            print("Usage: python deploy_public.py [test|docker|systemd]")
    else:
        deployment.deploy()

if __name__ == '__main__':
    main()