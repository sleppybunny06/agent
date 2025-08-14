#!/usr/bin/env python3
"""
Public Voice Assistant Web Application

A ChatGPT-style web interface for the voice assistant agent
that allows public access and user interaction.
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_socketio import SocketIO, emit, join_room, leave_room
import uuid
import time
import logging
import json
import os
from datetime import datetime, timedelta
import hashlib
import secrets

# Import our voice assistant components
from voice_agent import VoiceAgent
from task_handlers import TaskHandler
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(16)
socketio = SocketIO(app, cors_allowed_origins="*")

# Global variables
voice_agents = {}  # Store voice agents per session
task_handlers = {}  # Store task handlers per session
user_sessions = {}  # Store user session data
chat_history = {}  # Store chat history per session

class PublicVoiceAssistant:
    def __init__(self):
        self.config = Config()
        
    def create_user_session(self):
        """Create a new user session"""
        session_id = str(uuid.uuid4())
        user_sessions[session_id] = {
            'id': session_id,
            'created_at': datetime.now(),
            'last_activity': datetime.now(),
            'commands_count': 0,
            'status': 'active'
        }
        chat_history[session_id] = []
        return session_id
    
    def get_or_create_session(self, session_id=None):
        """Get existing session or create new one"""
        if session_id and session_id in user_sessions:
            # Update last activity
            user_sessions[session_id]['last_activity'] = datetime.now()
            return session_id
        else:
            return self.create_user_session()
    
    def add_chat_message(self, session_id, message_type, content, metadata=None):
        """Add message to chat history"""
        if session_id not in chat_history:
            chat_history[session_id] = []
        
        message = {
            'id': str(uuid.uuid4()),
            'type': message_type,  # 'user', 'assistant', 'system'
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'metadata': metadata or {}
        }
        
        chat_history[session_id].append(message)
        
        # Keep only last 100 messages per session
        if len(chat_history[session_id]) > 100:
            chat_history[session_id] = chat_history[session_id][-100:]
        
        return message
    
    def get_chat_history(self, session_id):
        """Get chat history for session"""
        return chat_history.get(session_id, [])
    
    def process_command(self, session_id, command):
        """Process user command"""
        try:
            # Get or create task handler for this session
            if session_id not in task_handlers:
                task_handlers[session_id] = TaskHandler()
            
            handler = task_handlers[session_id]
            
            # Add user message to chat
            self.add_chat_message(session_id, 'user', command)
            
            # Process the command
            result = handler.handle_command(command)
            
            # Add assistant response to chat
            self.add_chat_message(session_id, 'assistant', result, {
                'command_type': self.detect_command_type(command),
                'processing_time': time.time()
            })
            
            # Update session stats
            if session_id in user_sessions:
                user_sessions[session_id]['commands_count'] += 1
                user_sessions[session_id]['last_activity'] = datetime.now()
            
            return result
            
        except Exception as e:
            error_msg = f"Sorry, I encountered an error: {str(e)}"
            self.add_chat_message(session_id, 'system', error_msg, {'error': True})
            logger.error(f"Error processing command for session {session_id}: {e}")
            return error_msg
    
    def detect_command_type(self, command):
        """Detect the type of command"""
        command_lower = command.lower()
        
        if any(word in command_lower for word in ['movie', 'ticket', 'book']):
            return 'movie_booking'
        elif any(word in command_lower for word in ['youtube', 'video', 'play']):
            return 'youtube'
        elif any(word in command_lower for word in ['instagram', 'insta']):
            return 'instagram'
        elif any(word in command_lower for word in ['whatsapp', 'message', 'send']):
            return 'whatsapp'
        else:
            return 'general'
    
    def get_session_stats(self, session_id):
        """Get session statistics"""
        if session_id not in user_sessions:
            return None
        
        session_data = user_sessions[session_id]
        return {
            'session_id': session_id,
            'created_at': session_data['created_at'].isoformat(),
            'last_activity': session_data['last_activity'].isoformat(),
            'commands_count': session_data['commands_count'],
            'messages_count': len(chat_history.get(session_id, [])),
            'status': session_data['status']
        }

# Initialize the public assistant
public_assistant = PublicVoiceAssistant()

@app.route('/')
def landing():
    """Landing page"""
    return render_template('landing.html')

@app.route('/chat')
def chat():
    """Main chat interface"""
    # Get or create session
    session_id = session.get('session_id')
    if not session_id:
        session_id = public_assistant.create_user_session()
        session['session_id'] = session_id
    
    return render_template('chat_interface.html', session_id=session_id)

@app.route('/api/chat/send', methods=['POST'])
def send_message():
    """Send a message to the assistant"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        session_id = session.get('session_id')
        
        if not message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        if not session_id:
            session_id = public_assistant.create_user_session()
            session['session_id'] = session_id
        
        # Process the command
        response = public_assistant.process_command(session_id, message)
        
        # Get updated chat history
        history = public_assistant.get_chat_history(session_id)
        
        return jsonify({
            'success': True,
            'response': response,
            'session_id': session_id,
            'message_count': len(history)
        })
        
    except Exception as e:
        logger.error(f"Error in send_message: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/history')
def get_chat_history():
    """Get chat history for current session"""
    session_id = session.get('session_id')
    if not session_id:
        return jsonify({'messages': []})
    
    history = public_assistant.get_chat_history(session_id)
    return jsonify({'messages': history})

@app.route('/api/session/stats')
def get_session_stats():
    """Get session statistics"""
    session_id = session.get('session_id')
    if not session_id:
        return jsonify({'error': 'No active session'}), 404
    
    stats = public_assistant.get_session_stats(session_id)
    return jsonify(stats)

@app.route('/api/session/new', methods=['POST'])
def new_session():
    """Create a new session"""
    session_id = public_assistant.create_user_session()
    session['session_id'] = session_id
    
    # Add welcome message
    public_assistant.add_chat_message(
        session_id, 
        'assistant', 
        "👋 Hello! I'm your AI voice assistant. I can help you with:\n\n" +
        "🎬 **Movie Booking** - Book tickets for movies\n" +
        "📺 **YouTube** - Open videos and search content\n" +
        "📱 **Instagram** - Navigate profiles and content\n" +
        "💬 **WhatsApp** - Send messages to contacts\n\n" +
        "Just type your request and I'll help you get it done!"
    )
    
    return jsonify({'session_id': session_id})

@app.route('/api/examples')
def get_examples():
    """Get example commands"""
    examples = [
        {
            'category': 'Movie Booking',
            'icon': '🎬',
            'commands': [
                'Book movie ticket for Avengers',
                'Book ticket for Spider-Man at PVR',
                'Show movie timings for Batman'
            ]
        },
        {
            'category': 'YouTube',
            'icon': '📺',
            'commands': [
                'Open YouTube and play music',
                'Search for cooking tutorials',
                'Play latest tech reviews'
            ]
        },
        {
            'category': 'Instagram',
            'icon': '📱',
            'commands': [
                'Open Instagram',
                'Open Instagram profile john',
                'Show Instagram stories'
            ]
        },
        {
            'category': 'WhatsApp',
            'icon': '💬',
            'commands': [
                'Send message to John saying hello',
                'Message Mom I will be late',
                'Send WhatsApp message to Sarah'
            ]
        }
    ]
    
    return jsonify({'examples': examples})

@app.route('/api/status')
def get_system_status():
    """Get system status"""
    try:
        # Check browser availability
        from browser_manager import BrowserManager
        browser_manager = BrowserManager()
        available_browsers = browser_manager.get_available_browsers()
        
        status = {
            'system_status': 'online',
            'available_browsers': available_browsers,
            'active_sessions': len(user_sessions),
            'total_messages': sum(len(history) for history in chat_history.values()),
            'uptime': time.time(),
            'features': {
                'voice_recognition': True,
                'browser_automation': len(available_browsers) > 0,
                'multi_browser': len(available_browsers) > 1,
                'chat_interface': True
            }
        }
        
        return jsonify(status)
        
    except Exception as e:
        logger.error(f"Error getting system status: {e}")
        return jsonify({
            'system_status': 'limited',
            'error': str(e),
            'features': {
                'voice_recognition': False,
                'browser_automation': False,
                'chat_interface': True
            }
        })

# WebSocket events for real-time communication
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    session_id = session.get('session_id')
    if session_id:
        join_room(session_id)
        emit('connected', {'session_id': session_id})
        logger.info(f"Client connected to session {session_id}")

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    session_id = session.get('session_id')
    if session_id:
        leave_room(session_id)
        logger.info(f"Client disconnected from session {session_id}")

@socketio.on('send_message')
def handle_websocket_message(data):
    """Handle WebSocket message"""
    try:
        message = data.get('message', '').strip()
        session_id = session.get('session_id')
        
        if not message or not session_id:
            emit('error', {'message': 'Invalid message or session'})
            return
        
        # Process the command
        response = public_assistant.process_command(session_id, message)
        
        # Get the latest messages
        history = public_assistant.get_chat_history(session_id)
        latest_messages = history[-2:] if len(history) >= 2 else history
        
        # Emit response to the specific session room
        socketio.emit('message_response', {
            'messages': latest_messages,
            'response': response
        }, room=session_id)
        
    except Exception as e:
        logger.error(f"WebSocket message error: {e}")
        emit('error', {'message': str(e)})

def cleanup_old_sessions():
    """Clean up old inactive sessions"""
    cutoff_time = datetime.now() - timedelta(hours=24)
    
    sessions_to_remove = []
    for session_id, session_data in user_sessions.items():
        if session_data['last_activity'] < cutoff_time:
            sessions_to_remove.append(session_id)
    
    for session_id in sessions_to_remove:
        if session_id in user_sessions:
            del user_sessions[session_id]
        if session_id in chat_history:
            del chat_history[session_id]
        if session_id in task_handlers:
            task_handlers[session_id].close_browser()
            del task_handlers[session_id]
        if session_id in voice_agents:
            del voice_agents[session_id]
    
    if sessions_to_remove:
        logger.info(f"Cleaned up {len(sessions_to_remove)} old sessions")

if __name__ == '__main__':
    print("🚀 Starting Public Voice Assistant Web Application")
    print("=" * 60)
    print("🌐 Access URL: http://localhost:8000")
    print("📱 Mobile friendly: Yes")
    print("🎤 Voice commands: Supported")
    print("🤖 AI Assistant: Ready")
    print("=" * 60)
    
    # Run cleanup every hour
    import threading
    def periodic_cleanup():
        while True:
            time.sleep(3600)  # 1 hour
            cleanup_old_sessions()
    
    cleanup_thread = threading.Thread(target=periodic_cleanup, daemon=True)
    cleanup_thread.start()
    
    # Start the application
    socketio.run(app, host='0.0.0.0', port=8000, debug=False)