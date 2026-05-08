"""
Weather Forecast & Smart Advisory Module
"""
from .weather_api import fetch_weather_forecast, get_forecast_summary
from .weather_model import load_risk_rules, generate_advisory, get_crop_advisories

__all__ = [
    'fetch_weather_forecast',
    'get_forecast_summary',
    'load_risk_rules',
    'generate_advisory',
    'get_crop_advisories'
]

