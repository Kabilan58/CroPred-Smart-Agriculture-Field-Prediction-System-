from flask_socketio import emit
# from . import socketio  <-- Removed to avoid import loop/stale reference
from .simulator import farm_engine
from .ai_engine import ai_brain
from .automation import automation
import time
import threading

socketio = None  # Local reference

# Background Thread for Data Streaming
data_thread = None
thread_lock = threading.Lock()

def background_stream():
    """Streams data to all connected clients every 2 seconds."""
    while True:
        time.sleep(2)
        
        # 1. Get Physics Data
        env_data = farm_engine.get_readings()
        dev_data = farm_engine.get_devices()
        
        # 2. Run Local AI
        analysis = ai_brain.analyze(env_data)
        
        payload = {
            "sensors": env_data,
            "devices": dev_data,
            "analytics": analysis
        }
        
        # 3. Broadcast
        if socketio:
            socketio.emit('iot_update', payload, namespace='/iot')

def init_streaming_thread():
    global data_thread
    with thread_lock:
        if data_thread is None and socketio:
            data_thread = socketio.start_background_task(background_stream)

# --- Event Handlers ---

def register_events(socketio_instance):
    """Called from app.py to register handlers."""
    global socketio
    socketio = socketio_instance
    
    @socketio_instance.on('connect', namespace='/iot')
    def handle_connect():
        print("IoT Client Connected")
        init_streaming_thread()
        emit('connection_response', {'status': 'connected', 'msg': 'Syncing with Twin...'})

    @socketio_instance.on('control_device', namespace='/iot')
    def handle_control(data):
        """
        Expects: {'device': 'pump', 'action': 'TOGGLE'}
        """
        device = data.get('device')
        action = data.get('action', 'TOGGLE')
        
        success, msg = automation.execute_command(device, action)
        
        # Broadcast the new state immediately so all clients update
        emit('device_update', {
            'device': device, 
            'state': farm_engine.devices.get(device),
            'msg': msg
        }, namespace='/iot', broadcast=True)
