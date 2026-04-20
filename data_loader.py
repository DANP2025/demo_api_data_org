import json
import time
from typing import List, Dict, Optional
from api_client import FootballDataAPI
from database import FootballDatabase

class DataLoader:
    def __init__(self, api_key: str, db_path: str = "football_data.db"):
        self.api = FootballDataAPI(api_key)
        self.db = FootballDatabase(db_path)
    
    def load_argentina_competitions(self):
        """Cargar todas las competiciones de Argentina"""
        print("Cargando competiciones de Argentina...")
        
        try:
            competitions = self.api.get_argentina_competitions()
            
            for comp in competitions:
                print(f"Cargando competición: {comp['name']} (ID: {comp['id']})")
                self.db.insert_competition(comp)
                time.sleep(1)  # Respetar límites de la API
            
            print(f"Se cargaron {len(competitions)} competiciones de Argentina")
            return competitions
            
        except Exception as e:
            print(f"Error al cargar competiciones: {e}")
            return []
    
    def load_competition_teams(self, competition_id: int):
        """Cargar equipos de una competición específica"""
        print(f"Cargando equipos para competición {competition_id}...")
        
        try:
            teams_data = self.api.get_competition_teams(competition_id)
            teams = teams_data.get('teams', [])
            
            for team in teams:
                print(f"Cargando equipo: {team['name']} (ID: {team['id']})")
                self.db.insert_team(team)
                time.sleep(0.5)  # Pequeña pausa
            
            print(f"Se cargaron {len(teams)} equipos")
            return teams
            
        except Exception as e:
            print(f"Error al cargar equipos: {e}")
            return []
    
    def load_competition_matches(self, competition_id: int, season: Optional[int] = None):
        """Cargar partidos de una competición específica"""
        print(f"Cargando partidos para competición {competition_id}...")
        
        try:
            matches_data = self.api.get_competition_matches(competition_id, season)
            matches = matches_data.get('matches', [])
            
            for match in matches:
                print(f"Cargando partido: {match.get('homeTeam', {}).get('name', 'N/A')} vs {match.get('awayTeam', {}).get('name', 'N/A')}")
                self.db.insert_match(match)
                time.sleep(0.3)  # Pequeña pausa
            
            print(f"Se cargaron {len(matches)} partidos")
            return matches
            
        except Exception as e:
            print(f"Error al cargar partidos: {e}")
            return []
    
    def load_all_argentina_data(self):
        """Cargar todos los datos de fútbol argentino disponibles"""
        print("Iniciando carga completa de datos de fútbol argentino...")
        
        # Cargar competiciones
        competitions = self.load_argentina_competitions()
        
        if not competitions:
            print("No se pudieron cargar las competiciones")
            return
        
        # Para cada competición, cargar equipos y partidos
        for comp in competitions:
            comp_id = comp['id']
            comp_name = comp['name']
            
            print(f"\nProcesando competición: {comp_name}")
            
            # Cargar equipos
            teams = self.load_competition_teams(comp_id)
            
            # Cargar partidos de la temporada actual si existe
            current_season = comp.get('currentSeason')
            if current_season:
                season_id = current_season.get('id')
                matches = self.load_competition_matches(comp_id, season_id)
            
            # Pausa entre competiciones
            time.sleep(2)
        
        print("\nCarga de datos completada")
    
    def update_data(self):
        """Actualizar datos existentes"""
        print("Actualizando datos...")
        self.load_all_argentina_data()

def main():
    # Configuración
    API_KEY = "TU_API_KEY_AQUI"  # Reemplazar con tu API key real
    
    # Crear loader y cargar datos
    loader = DataLoader(API_KEY)
    
    # Probar conexión primero
    if loader.api.test_api_connection(API_KEY):
        print("Conexión exitosa, iniciando carga de datos...")
        loader.load_all_argentina_data()
    else:
        print("Error de conexión, revise su API key")

if __name__ == "__main__":
    main()
