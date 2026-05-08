import random
import time
import threading
from datetime import datetime

class FarmSimulator:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(FarmSimulator, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized: return
        self._initialized = True
        
        # --- PHYSICS STATE ---
        self.state = {
            "moisture": 62.5,       # %
            "temperature": 27.4,    # Celsius
            "humidity": 58.0,       # %
            "light_lux": 45000,     # Daylight
            "rainfall": 0.0,        # mm
            "npk": {"n": 140, "p": 45, "k": 50},
            "timestamp": None
        }
        
        # --- DEVICE STATE (Virtual) ---
        self.devices = {
            "pump": False,
            "fan": False,
            "sprinkler": False,
            "light_system": False,
            "shutter": False
        }

        # --- CONFIG ---
        self.running = True
        self.update_rate = 2.0 # Seconds per tick
        
        # Start Physics Thread
        self.thread = threading.Thread(target=self._physics_loop, daemon=True)
        self.thread.start()

    def _physics_loop(self):
        while self.running:
            time.sleep(self.update_rate)
            self._apply_natural_forces()
            self._apply_device_effects()
            self._add_noise()
            self._clamp_values()
            self.state["timestamp"] = datetime.now().isoformat()

    def _apply_natural_forces(self):
        """Simulate nature: drying soil, cooling at night, etc."""
        # Soil dries naturally
        if not self.devices["pump"] and not self.devices["sprinkler"]:
            self.state["moisture"] -= random.uniform(0.05, 0.2)
        
        # Temperature fluctuation (Simple Day/Night proxy)
        # In a real sim, we'd use time of day. Here we just drift.
        self.state["temperature"] += random.uniform(-0.1, 0.1)

    def _apply_device_effects(self):
        """Apply active device effects to the environment."""
        if self.devices["pump"]:
            self.state["moisture"] += 1.5 # Fast irrigation
        
        if self.devices["sprinkler"]:
            self.state["moisture"] += 0.5 # Slow irrigation
            self.state["humidity"] += 0.8
            self.state["temperature"] -= 0.2 # Cooling effect
            
        if self.devices["fan"]:
            self.state["temperature"] -= 0.4
            self.state["humidity"] -= 0.5

        if self.devices["light_system"]:
            self.state["light_lux"] = max(self.state["light_lux"], 60000)

    def _add_noise(self):
        """Add sensor noise for realism."""
        self.state["moisture"] += random.uniform(-0.2, 0.2)
        self.state["temperature"] += random.uniform(-0.1, 0.1)
        self.state["humidity"] += random.uniform(-0.5, 0.5)
        self.state["light_lux"] += random.randint(-500, 500)

    def _clamp_values(self):
        self.state["moisture"] = max(0, min(100, self.state["moisture"]))
        self.state["temperature"] = max(-10, min(60, self.state["temperature"]))
        self.state["humidity"] = max(0, min(100, self.state["humidity"]))
        self.state["light_lux"] = max(0, self.state["light_lux"])

    def get_readings(self):
        return self.state.copy()

    def get_devices(self):
        return self.devices.copy()

    def toggle_device(self, device_name):
        if device_name in self.devices:
            self.devices[device_name] = not self.devices[device_name]
            return True
        return False

# Singleton Export
farm_engine = FarmSimulator()
