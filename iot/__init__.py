from flask import Blueprint

iot_bp = Blueprint('iot', __name__, template_folder='templates', static_folder='static')

# SocketIO instance placeholder (will be initialized in app.py)
socketio = None

def init_iot_socket(sio):
    global socketio
    socketio = sio
    from . import events
    events.register_events(socketio)

from . import routes
