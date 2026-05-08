"""
Weather API module for fetching 7-day forecast from Open-Meteo API
Coordinates: Ramanathapuram, Tamil Nadu (latitude=9.37, longitude=78.83)
"""
import requests
import pandas as pd
from datetime import datetime, timedelta


def fetch_weather_forecast(latitude=9.37, longitude=78.83, days=7):
    """
    Fetch 7-day weather forecast from Open-Meteo API
    
    Parameters:
    -----------
    latitude : float
        Latitude coordinate (default: 9.37 for Ramanathapuram)
    longitude : float
        Longitude coordinate (default: 78.83 for Ramanathapuram)
    days : int
        Number of days to forecast (default: 7)
    
    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: date, temp_max, temp_min, precipitation, humidity_avg, wind_speed_avg
    """
    try:
        # Open-Meteo API endpoint (no API key needed)
        base_url = "https://api.open-meteo.com/v1/forecast"
        
        # Parameters for the API request
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode",
            "hourly": "relative_humidity_2m,windspeed_10m,weathercode",
            "timezone": "Asia/Kolkata",
            "forecast_days": days
        }
        
        # Make API request
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Extract daily data
        daily = data.get("daily", {})
        hourly = data.get("hourly", {})
        
        # Get dates
        dates = daily.get("time", [])
        temp_max = daily.get("temperature_2m_max", [])
        temp_min = daily.get("temperature_2m_min", [])
        precipitation = daily.get("precipitation_sum", [])
        weathercode = daily.get("weathercode", [])
        
        # Get hourly data for humidity and wind speed
        hourly_time = hourly.get("time", [])
        hourly_humidity = hourly.get("relative_humidity_2m", [])
        hourly_wind = hourly.get("windspeed_10m", [])
        
        # Calculate daily averages for humidity and wind speed
        humidity_avg_list = []
        wind_speed_avg_list = []
        
        for date in dates:
            # Find all hourly data for this date
            date_str = date.split("T")[0] if "T" in date else date
            hourly_indices = [i for i, t in enumerate(hourly_time) 
                            if isinstance(t, str) and t.startswith(date_str)]
            
            if hourly_indices:
                # Calculate average humidity for the day
                day_humidities = [hourly_humidity[i] for i in hourly_indices 
                                if i < len(hourly_humidity) and hourly_humidity[i] is not None]
                humidity_avg = sum(day_humidities) / len(day_humidities) if day_humidities else 0
                
                # Calculate average wind speed for the day
                day_winds = [hourly_wind[i] for i in hourly_indices 
                           if i < len(hourly_wind) and hourly_wind[i] is not None]
                wind_speed_avg = sum(day_winds) / len(day_winds) if day_winds else 0
            else:
                # If no hourly data, use default values or calculate from available data
                humidity_avg = 65.0  # Default humidity
                wind_speed_avg = 10.0  # Default wind speed
            
            humidity_avg_list.append(round(humidity_avg, 2))
            wind_speed_avg_list.append(round(wind_speed_avg, 2))
        
        # Create DataFrame
        df = pd.DataFrame({
            "date": dates,
            "temp_max": temp_max,
            "temp_min": temp_min,
            "precipitation": precipitation,
            "humidity_avg": humidity_avg_list,
            "wind_speed_avg": wind_speed_avg_list,
            "weathercode": weathercode if weathercode else [0] * len(dates)
        })
        
        # Convert date strings to datetime
        df["date"] = pd.to_datetime(df["date"])
        
        # Format date for display
        df["date_str"] = df["date"].dt.strftime("%Y-%m-%d")
        df["day_name"] = df["date"].dt.strftime("%A")
        
        return df
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching weather data: {str(e)}")
        return None
    except Exception as e:
        print(f"Error processing weather data: {str(e)}")
        return None


def get_forecast_summary(df):
    """
    Get a summary of the forecast data
    
    Parameters:
    -----------
    df : pd.DataFrame
        Forecast DataFrame from fetch_weather_forecast
    
    Returns:
    --------
    dict
        Summary statistics
    """
    if df is None or df.empty:
        return None
    
    summary = {
        "avg_temp_max": round(df["temp_max"].mean(), 2),
        "avg_temp_min": round(df["temp_min"].mean(), 2),
        "total_precipitation": round(df["precipitation"].sum(), 2),
        "avg_humidity": round(df["humidity_avg"].mean(), 2),
        "avg_wind_speed": round(df["wind_speed_avg"].mean(), 2),
        "max_precipitation_day": df.loc[df["precipitation"].idxmax(), "date_str"] if not df.empty else None
    }
    
    return summary

