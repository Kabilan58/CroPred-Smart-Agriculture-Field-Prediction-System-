class LocalAIEngine:
    def __init__(self):
        self.alerts = []
        self.stress_history = []

    def analyze(self, sensor_data):
        """
        Analyze sensor data to generate:
        1. Stress Score (0-100)
        2. Rule-Based Alerts
        3. Simple Advice
        """
        stress_score = self._calculate_stress(sensor_data)
        new_alerts = self._check_rules(sensor_data)
        advice = self._generate_advice(stress_score, new_alerts)
        
        return {
            "stress_score": stress_score,
            "alerts": new_alerts,
            "advice": advice
        }

    def _calculate_stress(self, data):
        """
        Simplified Stress Index Model.
        0 = Healthy, 100 = Dead
        """
        score = 0
        
        # Moisture Stress (Ideal: 40-70)
        m = data['moisture']
        if m < 30: score += (30 - m) * 1.5  # Drought stress is heavy
        elif m > 80: score += (m - 80) * 1.0 # Waterlogging
        
        # Temp Stress (Ideal: 20-30)
        t = data['temperature']
        if t < 15: score += (15 - t) * 2.0
        elif t > 35: score += (t - 35) * 2.0
        
        # Humidity Stress
        h = data['humidity']
        if h < 30: score += 5
        elif h > 85: score += 10 # Disease risk
        
        return min(100, round(score))

    def _check_rules(self, data):
        alerts = []
        
        # Critical Rules
        if data['moisture'] < 20:
            alerts.append({"level": "critical", "msg": "Critical Drought Detected", "code": "M_CRIT"})
        
        if data['temperature'] > 40:
            alerts.append({"level": "damage", "msg": "Extreme Heat Stress", "code": "T_HIGH"})
            
        # Warning Rules
        if data['moisture'] < 40 and data['moisture'] >= 20:
            alerts.append({"level": "warning", "msg": "Low Soil Moisture", "code": "M_LOW"})
            
        if data['humidity'] > 90:
             alerts.append({"level": "warning", "msg": "High Humidity (Fungal Risk)", "code": "H_HIGH"})
             
        return alerts

    def _generate_advice(self, stress, alerts):
        if not alerts and stress < 20:
            return "Conditions are optimal. Maintain current schedule."
            
        if any(a['code'] == 'M_CRIT' for a in alerts):
            return "IMMEDIATE ACTION: Engage irrigation pump for 45 mins."
            
        if any(a['code'] == 'T_HIGH' for a in alerts):
            return "Deploy shade nets and activate misting/fan systems."
            
        if stress > 50:
             return "Crop under significant stress. Check moisture and temp levels."
             
        return "Monitor closely. Minor deviations detected."

ai_brain = LocalAIEngine()
