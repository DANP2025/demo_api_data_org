import requests
import json
from typing import Dict, List, Optional
import time

class FootballDataAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.football-data.org/v4"
        self.headers = {
            'X-Auth-Token': api_key
        }
    
    def get_competitions(self) -> Dict:
        """Obtener todas las competiciones disponibles"""
        url = f"{self.base_url}/competitions"
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Error {response.status_code}: {response.text}")
    
    def get_argentina_competitions(self) -> List[Dict]:
        """Obtener competiciones de Argentina"""
        competitions = self.get_competitions()
        argentina_competitions = []
        
        for comp in competitions.get('competitions', []):
            if comp.get('area', {}).get('name') == 'Argentina':
                argentina_competitions.append(comp)
        
        return argentina_competitions
    
    def get_competition_teams(self, competition_id: int) -> Dict:
        """Obtener equipos de una competición específica"""
        url = f"{self.base_url}/competitions/{competition_id}/teams"
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Error {response.status_code}: {response.text}")
    
    def get_competition_matches(self, competition_id: int, season: Optional[int] = None) -> Dict:
        """Obtener partidos de una competición específica"""
        url = f"{self.base_url}/competitions/{competition_id}/matches"
        if season:
            url += f"?season={season}"
        
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Error {response.status_code}: {response.text}")
    
    def get_team_matches(self, team_id: int) -> Dict:
        """Obtener partidos de un equipo específico"""
        url = f"{self.base_url}/teams/{team_id}/matches"
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Error {response.status_code}: {response.text}")

# Función para probar la API
def test_api_connection(api_key: str):
    """Probar la conexión con la API"""
    try:
        api = FootballDataAPI(api_key)
        competitions = api.get_competitions()
        print(f"Conexión exitosa. Se encontraron {competitions.get('count', 0)} competiciones")
        
        argentina_comps = api.get_argentina_competitions()
        print(f"Competiciones de Argentina encontradas: {len(argentina_comps)}")
        
        for comp in argentina_comps:
            print(f"- {comp['name']} (ID: {comp['id']})")
        
        return True
    except Exception as e:
        print(f"Error de conexión: {e}")
        return False

if __name__ == "__main__":
    # Reemplaza con tu API key real
    API_KEY = "TU_API_KEY_AQUI"
    test_api_connection(API_KEY)
