import requests
import os
from dotenv import load_dotenv
from database import DatabaseManager

load_dotenv()

class WeatherManager:
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.icon_mapping = {
            '01d': 'sun.png',       
            '01n': 'moon.png',     
            '02d': 'partly-cloudy.png',
            '02n': 'partly-cloudy-night.png',
            '03d': 'cloud.png',
            '09n': 'rain.png',
            '13d': 'snow.png',
            

        }

    def get_current_weather(self, user_id, location=None):
        """Récupère les données météo actuelles depuis l'API OpenWeatherMap"""
        if not location:
            location = self.db_manager.get_user_location(user_id)
            if not location:
                location = "Rabat"  # Valeur par défaut
        
        api_key = os.getenv('WEATHER_API_KEY')
        if not api_key:
            print("Clé API météo manquante")
            return None
        
        try:
            base_url = "http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': location,
                'appid': api_key,
                'units': 'metric',
                'lang': 'fr'
            }
            
            response = requests.get(base_url, params=params)
            data = response.json()
            
            if response.status_code == 200:
                return {
                    'temp': round(data['main']['temp']),
                    'feels_like': round(data['main']['feels_like']),
                    'humidity': data['main']['humidity'],
                    'pressure': data['main']['pressure'],
                    'wind_speed': round(data['wind']['speed'] * 3.6, 1),  # Conversion en km/h
                    'condition': data['weather'][0]['description'].capitalize(),
                    'icon': data['weather'][0]['icon'],
                    'location': f"{data['name']}, {data['sys']['country']}",
                    'sunrise': data['sys']['sunrise'],
                    'sunset': data['sys']['sunset']
                }
            else:
                print(f"Erreur API météo: {data.get('message', 'Unknown error')}")
                return self._get_default_weather_data(location)
                
        except Exception as e:
            print(f"Erreur lors de la récupération des données météo: {str(e)}")
            return self._get_default_weather_data(location)

    def get_weather_icon(self, icon_code):
        """Convertit le code d'icône OpenWeatherMap en chemin local"""
        return f"icons/{self.icon_mapping.get(icon_code, 'sun.png')}"

    def _get_default_weather_data(self, location):
        """Retourne des données météo par défaut"""
        return {
            'temp': '--',
            'feels_like': '--',
            'humidity': '--',
            'pressure': '--',
            'wind_speed': '--',
            'condition': 'Données indisponibles',
            'icon': '01d',
            'location': location,
            'sunrise': '--',
            'sunset': '--'
        }