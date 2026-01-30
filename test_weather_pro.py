import unittest
from unittest.mock import patch, Mock
from weather_pro import get_weather, get_coordinates, fetch_weather_data

class TestWeatherApp(unittest.TestCase):
    """Suite de pruebas profesionales para Weather App"""

    def test_empty_input_validation(self):
        """Prueba Unitaria: Valida que maneje entradas vacías correctamente."""
        result = get_weather("")
        self.assertIn("error", result)
        self.assertIn("entrada vacía", result["error"])

    @patch('weather_pro.requests.get')
    def test_successful_weather_request(self, mock_get):
        """Prueba de Integración (Mockeada): Flujo completo exitoso."""
        # 1. Simular respuesta de Geocodificación
        mock_geo_response = Mock()
        mock_geo_response.json.return_value = {
            "results": [{"latitude": 35.6895, "longitude": 139.6917}]
        }
        mock_geo_response.raise_for_status = Mock()

        # 2. Simular respuesta de Clima
        mock_weather_response = Mock()
        mock_weather_response.json.return_value = {
            "current_weather": {"temperature": 15.5, "windspeed": 10.0, "is_day": 1}
        }
        mock_weather_response.raise_for_status = Mock()

        # Configurar el mock para devolver respuestas diferentes en cada llamada
        mock_get.side_effect = [mock_geo_response, mock_weather_response]

        # Ejecutar
        result = get_weather("Tokyo")

        # Afirmar resultado
        self.assertEqual(result["city"], "Tokyo")
        self.assertEqual(result["temperature"], 15.5)
        self.assertNotIn("error", result)

    @patch('weather_pro.requests.get')
    def test_city_not_found(self, mock_get):
        """Prueba de Edge Case: Ciudad no encontrada en la API."""
        mock_response = Mock()
        mock_response.json.return_value = {"results": []} # API devuelve lista vacía
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        result = get_weather("CiudadInventada")
        self.assertIn("No se encontraron coordenadas", result["error"])

    @patch('weather_pro.requests.get')
    def test_network_timeout_handling(self, mock_get):
        """Prueba de Edge Case: Timeout de la red."""
        # Simular que requests.get lanza una excepción de Timeout
        mock_get.side_effect = requests.exceptions.Timeout()

        result = get_weather("SlowCity")
        self.assertIn("Error al conectar con el servicio de clima", result["error"])

if __name__ == '__main__':
    unittest.main()