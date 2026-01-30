from flask import Flask, render_template, request
import requests
from typing import Dict, Optional, Tuple, List

# --- CONFIGURACIÓN ---
app = Flask(__name__, template_folder='.') # Archivos al mismo nivel

GEO_API_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_SECONDS = 5

# --- FUNCIONES API EXISTENTES ---
def get_coordinates(city: str) -> Optional[Tuple[float, float]]:
    if not city or city.strip() == "": return None
    params = {"name": city, "count": 1, "format": "json"}
    try:
        response = requests.get(GEO_API_URL, params=params, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        data = response.json()
        results = data.get("results")
        if results: return (results[0]["latitude"], results[0]["longitude"])
    except (requests.RequestException, ValueError): pass
    return None

def fetch_weather_data(lat: float, lon: float) -> Optional[Dict]:
    params = {"latitude": lat, "longitude": lon, "current_weather": True}
    try:
        response = requests.get(WEATHER_API_URL, params=params, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        return response.json()
    except requests.RequestException: return None

# --- NUEVA FUNCIÓN PROFESIONAL: PRONÓSTICO 7 DÍAS ---
def fetch_forecast_data(lat: float, lon: float) -> Optional[Dict]:
    """
    Obtiene datos diarios (máximos, mínimos) para graficar.
    """
    params = {
        "latitude": lat, 
        "longitude": lon, 
        "daily": "temperature_2m_max,temperature_2m_min",
        "timezone": "auto"
    }
    try:
        response = requests.get(WEATHER_API_URL, params=params, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        return response.json()
    except requests.RequestException: return None

def get_weather(city: str) -> Dict:
    coords = get_coordinates(city)
    if not coords: return {"error": f"Ciudad '{city}' no encontrada."}
    
    # Llamada 1: Clima actual
    current_data = fetch_weather_data(coords[0], coords[1])
    if not current_data: return {"error": "Error de API actual."}
    
    current = current_data.get("current_weather", {})
    
    # Llamada 2: Pronóstico 7 días (Avanzado)
    forecast_data = fetch_forecast_data(coords[0], coords[1])
    
    result = {
        "city": city,
        "current": {
            "temp": current.get("temperature"),
            "wind": current.get("windspeed"),
            "is_day": current.get("is_day")
        },
        "forecast": None # Se llenará si hay datos
    }
    
    if forecast_data and "daily" in forecast_data:
        result["forecast"] = {
            "dates": forecast_data["daily"]["time"],
            "max_temps": forecast_data["daily"]["temperature_2m_max"],
            "min_temps": forecast_data["daily"]["temperature_2m_min"]
        }
        
    return result

# --- RUTA FLASK ---
@app.route('/', methods=['GET', 'POST'])
def index():
    weather_data = None
    error = None
    
    if request.method == 'POST':
        city = request.form.get('city')
        result = get_weather(city)
        
        if "error" in result:
            error = result['error']
        else:
            weather_data = result
            
    return render_template('index.html', weather_data=weather_data, error=error)

if __name__ == "__main__":
    app.run(debug=True)