
# Soil Type to Average NPK Values Mapping
# Values are approximations based on general agricultural data for Indian soils

soil_npk = {
    "clayey": {"N": 120, "P": 35, "K": 30},
    "sandy": {"N": 60, "P": 20, "K": 60},
    "loamy": {"N": 100, "P": 45, "K": 50},
    "black": {"N": 80, "P": 30, "K": 40},
    "red": {"N": 70, "P": 25, "K": 35},
    "alluvial": {"N": 110, "P": 40, "K": 45}
}

def get_soil_npk(soil_type):
    """
    Returns the N, P, K values for a given soil type.
    Case-insensitive lookup.
    """
    if not soil_type:
        return None
    
    key = soil_type.lower().strip()
    return soil_npk.get(key)
