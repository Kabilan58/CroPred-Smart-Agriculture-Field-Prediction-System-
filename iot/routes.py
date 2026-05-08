print("--- IOT ROUTES MODULE LOADED ---")
from flask import render_template, jsonify
from . import iot_bp
from .simulator import farm_engine
from .automation import automation

@iot_bp.route('/dashboard')
def dashboard():
    """Renders the Premium IoT Digital Dashboard."""
    return render_template('iot_dashboard.html', title="IoT Command Center | CroPred")

@iot_bp.route('/api/status')
def api_status():
    """HTTP Fallback for status (useful for debug)."""
    return jsonify({
        "environment": farm_engine.get_readings(),
        "devices": farm_engine.get_devices()
    })
