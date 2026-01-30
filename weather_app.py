import requests

def get_weather(city):
    """
    Obtiene el clima actual para una ciudad específica.
    Maneja geocodificación, validaciones de entrada y errores de red.
    """
    
    # --- CASO LÍMITE: Validación de entrada vacía ---
    if not city or city.strip() == "":
        return {"error": "Error: El nombre de la ciudad no puede estar vacío."}

    # --- PASO 1: Geocodificación ---
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&format=json"

    try:
        geo_response = requests.get(geo_url, timeout=5)
        geo_response.raise_for_status() 
        geo_data = geo_response.json()

        if not geo_data.get("results"):
            return {"error": f"Error: No se encontró la ciudad '{city}'."}

        lat = geo_data["results"][0]["latitude"]
        lon = geo_data["results"][0]["longitude"]

    except requests.exceptions.Timeout:
        return {"error": "Error de red: La solicitud tardó demasiado (Timeout)."}
    except requests.exceptions.RequestException as e:
        return {"error": f"Error de conexión con API de Geocodificación: {e}"}

    # --- PASO 2: Obtener el Clima ---
    weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"

    try:
        weather_response = requests.get(weather_url, timeout=5)
        weather_response.raise_for_status()
        weather_data = weather_response.json()
        current = weather_data.get("current_weather", {})
        
        return {
            "city": city,
            "temperature": current.get("temperature"),
            "windspeed": current.get("windspeed"),
            "weather_code": current.get("weathercode")
        }

    except requests.exceptions.RequestException as e:
        return {"error": f"Error al obtener datos del clima: {e}"}


# --- INTERFAZ DE CONSOLA MANUAL ---
if __name__ == "__main__":
    print("--- Aplicación del Clima (Prueba Manual) ---")
    print("Escribe 'salir' o 'exit' para terminar el programa.\n")

    while True: # Bucle infinito para probar tantas veces como quieras
        # Solicitar datos al usuario
        user_input = input("📍 Ingresa el nombre de una ciudad: ")

        # Condición para salir del bucle
        if user_input.lower() in ['salir', 'exit']:
            print("👋 ¡Hasta luego!")
            break

        # Llamar a la función
        result = get_weather(user_input)

        # Mostrar resultados formateados
        if "error" in result:
            print(f"❌ {result['error']}\n")
        else:
            print(f"✅ Clima en {result['city']}")
            print(f"   🌡️ Temperatura: {result['temperature']}°C")
            print(f"   💨 Viento: {result['windspeed']} km/h")
            print("-" * 30 + "\n") # Línea separadora