from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import threading
import logging
from voice_agent import VoiceAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global voice agent instance
voice_agent = None
agent_thread = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start_agent', methods=['POST'])
def start_agent():
    global voice_agent, agent_thread
    
    try:
        if voice_agent is None or not voice_agent.is_listening:
            voice_agent = VoiceAgent()
            voice_agent.start_listening()
            
            # Start agent in a separate thread
            agent_thread = threading.Thread(target=run_agent)
            agent_thread.daemon = True
            agent_thread.start()
            
            return jsonify({'status': 'success', 'message': 'Voice agent started'})
        else:
            return jsonify({'status': 'info', 'message': 'Voice agent already running'})
            
    except Exception as e:
        logger.error(f"Error starting agent: {e}")
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/stop_agent', methods=['POST'])
def stop_agent():
    global voice_agent
    
    try:
        if voice_agent and voice_agent.is_listening:
            voice_agent.stop_listening()
            return jsonify({'status': 'success', 'message': 'Voice agent stopped'})
        else:
            return jsonify({'status': 'info', 'message': 'Voice agent not running'})
            
    except Exception as e:
        logger.error(f"Error stopping agent: {e}")
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/manual_command', methods=['POST'])
def manual_command():
    global voice_agent
    
    try:
        data = request.get_json()
        command = data.get('command', '')
        
        if not command:
            return jsonify({'status': 'error', 'message': 'No command provided'})
            
        if voice_agent:
            voice_agent.manual_command(command)
            return jsonify({'status': 'success', 'message': f'Command queued: {command}'})
        else:
            return jsonify({'status': 'error', 'message': 'Voice agent not initialized'})
            
    except Exception as e:
        logger.error(f"Error processing manual command: {e}")
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/status')
def get_status():
    global voice_agent
    
    # Get browser information
    browser_info = None
    available_browsers = []
    
    try:
        from browser_manager import BrowserManager
        browser_manager = BrowserManager()
        available_browsers = browser_manager.get_available_browsers()
        
        if voice_agent and hasattr(voice_agent, 'task_handler'):
            browser_info = voice_agent.task_handler.get_browser_info()
    except Exception as e:
        logger.error(f"Error getting browser info: {e}")
    
    status = {
        'agent_running': voice_agent is not None and voice_agent.is_listening,
        'wake_word': voice_agent.config.WAKE_WORD if voice_agent else 'Not set',
        'commands_in_queue': voice_agent.command_queue.qsize() if voice_agent else 0,
        'available_browsers': available_browsers,
        'current_browser': browser_info.get('browser_type') if browser_info else None,
        'browser_version': browser_info.get('browser_version') if browser_info else None
    }
    
    return jsonify(status)

@socketio.on('connect')
def handle_connect():
    logger.info('Client connected to WebSocket')
    emit('status', {'message': 'Connected to Voice Agent'})

@socketio.on('disconnect')
def handle_disconnect():
    logger.info('Client disconnected from WebSocket')

@socketio.on('start_agent')
def handle_start_agent():
    result = start_agent()
    emit('agent_status', result.get_json())

@socketio.on('stop_agent')
def handle_stop_agent():
    result = stop_agent()
    emit('agent_status', result.get_json())

@socketio.on('send_command')
def handle_send_command(data):
    command = data.get('command', '')
    result = manual_command()
    emit('command_result', result.get_json())

@app.route('/api/switch_browser', methods=['POST'])
def switch_browser():
    global voice_agent
    
    try:
        data = request.get_json()
        browser_type = data.get('browser_type', '')
        
        if not browser_type:
            return jsonify({'status': 'error', 'message': 'No browser type specified'})
        
        if voice_agent and hasattr(voice_agent, 'task_handler'):
            result = voice_agent.task_handler.switch_browser(browser_type)
            return jsonify({'status': 'success', 'message': result})
        else:
            return jsonify({'status': 'error', 'message': 'Voice agent not initialized'})
            
    except Exception as e:
        logger.error(f"Error switching browser: {e}")
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/test_browsers')
def test_browsers():
    try:
        from browser_manager import BrowserManager
        browser_manager = BrowserManager()
        available_browsers = browser_manager.get_available_browsers()
        
        return jsonify({
            'status': 'success',
            'available_browsers': available_browsers,
            'message': f'Found {len(available_browsers)} available browsers'
        })
        
    except Exception as e:
        logger.error(f"Error testing browsers: {e}")
        return jsonify({'status': 'error', 'message': str(e)})

def run_agent():
    """Run the voice agent in background"""
    global voice_agent
    
    try:
        while voice_agent and voice_agent.is_listening:
            # Emit status updates via WebSocket
            if voice_agent.command_queue.qsize() > 0:
                socketio.emit('queue_update', {
                    'commands_in_queue': voice_agent.command_queue.qsize()
                })
            
            threading.Event().wait(1)  # Check every second
            
    except Exception as e:
        logger.error(f"Error in agent thread: {e}")

if __name__ == '__main__':
    # Create templates directory and basic template
    import os
    os.makedirs('templates', exist_ok=True)
    
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)