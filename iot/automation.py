from .simulator import farm_engine

class AutomationController:
    """
    Handles device control logic.
    Bridge between AI decisions/User Input and Hardware (or Simulator).
    """
    
    def execute_command(self, device, action):
        """
        Execute a simulated or real command.
        action: 'ON', 'OFF', 'TOGGLE'
        """
        current_state = farm_engine.devices.get(device, False)
        
        if action == 'TOGGLE':
            new_state = not current_state
        elif action == 'ON':
            new_state = True
        elif action == 'OFF':
            new_state = False
        else:
            return False, "Invalid Action"
            
        # Hardware abstraction here (e.g., if use_gpio: GPIO.output(pin, new_state))
        
        # For now, update simulator
        if device in farm_engine.devices:
            farm_engine.devices[device] = new_state
            return True, f"{device} turned {'ON' if new_state else 'OFF'}"
            
        return False, "Device Not Found"

    def get_all_states(self):
        return farm_engine.get_devices()

automation = AutomationController()
