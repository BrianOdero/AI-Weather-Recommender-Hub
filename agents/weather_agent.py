# agents/weather_agent.py
# ─────────────────────────────────────────────────────────────────────────────
# Agent Node 1 — Weather Fetcher
#
# Responsibility:
#   • Reads `location` from the shared AgentState.
#   • Calls the OpenWeatherMap Current Weather endpoint.
#   • Extracts temperature, condition, description, humidity, and wind speed.
#   • Writes the result to `current_weather` in the state.
#
# On failure the node returns a safe fallback so the graph can still continue.
# ─────────────────────────────────────────────────────────────────────────────


import os # For environment variable access
import requests # For making HTTP requests to the weather API
from typing import Dict, Any # For type annotations
from state import AgentState # Importing the shared state definition

import sys # For logging errors to stderr

import os


# CONSTANTS
OPENWEATHERMAP_API_KEY = os.getenv("OPENWEATHERMAP_API_KEY") # API key from environment variable
OPENWEATHERMAP_URL = "https://api.openweathermap.org/data/2.5/weather" # Base URL for the weather API

# Fallback returned wqhen the api call fails: keeps the graph running and allows us to test the recommender node without making real API calls.
FALLBACK_WEATHER: Dict[str, Any] = {
    "temp_celsius": 22.0,
    "feels_like_celsius": 22.0,
    "condition": "Clear",
    "description": "clear sky (fallback — API unavailable)",
    "humidity": 55,
    "wind_speed_ms": 3.0,
    "visibility_km": 10.0,
}

# Node functions
def fetch_weather_node(state: AgentState) -> dict:
    """
    LangGraph node: fetches current weather for `state["location"]`.
 
    Returns:
        dict with key `current_weather` to merge into the shared state.
    """
    
    location: str = state["location"] # Read location from the shared state
    api_key: str | None = os.getenv("OPENWEATHERMAP_API_KEY")
    
    if not api_key:
        print("Error: OPENWEATHERMAP_API_KEY environment variable not set.", file=sys.stderr)
        return {"current_weather": FALLBACK_WEATHER}
    
    params = {
        "q": location,
        "appid": api_key,
        "units": "metric", # Get temperature in Celsius
    }
    
    try:
        response = requests.get(OPENWEATHERMAP_URL, params=params, timeout=5)
        response.raise_for_status() # Raise an error for bad status codes
        data = response.json()
        
        weather_info: Dict[str, Any] = {
            "temp_celsius":       round(data["main"]["temp"], 1),
            "feels_like_celsius": round(data["main"]["feels_like"], 1),
            "condition":          data["weather"][0]["main"],          # 'Rain', 'Clear', etc.
            "description":        data["weather"][0]["description"],   # 'light rain', etc.
            "humidity":           data["main"]["humidity"],            # %
            "wind_speed_ms":      data.get("wind", {}).get("speed", 0.0),
            "visibility_km":      round(data.get("visibility", 10000) / 1000, 1),
        }
        
        print(
            f"[Agent 1 ✅ ]: Weather fetched for '{location}' — "
            f"{weather_info['condition']}, {weather_info['temp_celsius']}°C, "
            f"humidity {weather_info['humidity']}%"
        )
        
        
        return {"current_weather": weather_info}
    
    except requests.exceptions.HTTPError as http_err:
        print(f"[Agent 1 ❌ ]: HTTP error — {http_err}. Falling back to defaults.")
    except requests.exceptions.ConnectionError:
        print("[Agent 1 ❌ ]: Network unreachable. Falling back to defaults.")
    except requests.exceptions.Timeout:
        print("[Agent 1 ❌ ]: Request timed out. Falling back to defaults.")
    except Exception as exc:  # noqa: BLE001
        print(f"[Agent 1 ❌ ]: Unexpected error — {exc}. Falling back to defaults.")
 
    return {"current_weather": FALLBACK_WEATHER}