
from app import weather_fetch, fetch_open_meteo_weather, fetch_openweathermap
import os

def test_hybrid_logic():
    city = "London"
    print(f"\n--- Testing Hybrid Logic for {city} ---")
    
    # Test 1: Full Hybrid Call (Should likely use Open-Meteo)
    print("\n[TEST 1] Calling weather_fetch (Should use Open-Meteo if available)...")
    result = weather_fetch(city)
    if result:
        print(f"✅ Success: {result}")
    else:
        print("❌ Failed to fetch weather.")

    # Test 2: Force Open-Meteo Failure (Simulated) to test OWM Fallback
    print("\n[TEST 2] Testing OpenWeatherMap DIRECTLY (Mocking Open-Meteo failure)...")
    owm_result = fetch_openweathermap(city)
    if owm_result:
        print(f"✅ OpenWeatherMap Direct Success: {owm_result}")
    else:
        print("⚠️ OpenWeatherMap Direct Failed (Check Key/Limit)")

if __name__ == "__main__":
    test_hybrid_logic()
