import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional

class FootballDatabase:
    def __init__(self, db_path: str = "football_data.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Inicializar la base de datos con las tablas necesarias"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabla de áreas (países)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS areas (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                code TEXT,
                flag TEXT
            )
        ''')
        
        # Tabla de competiciones
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS competitions (
                id INTEGER PRIMARY KEY,
                area_id INTEGER,
                name TEXT NOT NULL,
                code TEXT,
                type TEXT,
                emblem TEXT,
                plan TEXT,
                current_season_id INTEGER,
                number_of_available_seasons INTEGER,
                last_updated TEXT,
                FOREIGN KEY (area_id) REFERENCES areas (id)
            )
        ''')
        
        # Tabla de temporadas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS seasons (
                id INTEGER PRIMARY KEY,
                competition_id INTEGER,
                start_date TEXT,
                end_date TEXT,
                current_matchday INTEGER,
                winner_id INTEGER,
                FOREIGN KEY (competition_id) REFERENCES competitions (id)
            )
        ''')
        
        # Tabla de equipos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS teams (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                short_name TEXT,
                tla TEXT,
                crest TEXT,
                address TEXT,
                website TEXT,
                founded INTEGER,
                club_colors TEXT,
                venue TEXT,
                last_updated TEXT
            )
        ''')
        
        # Tabla de partidos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY,
                competition_id INTEGER,
                season_id INTEGER,
                utc_date TEXT,
                status TEXT,
                matchday INTEGER,
                home_team_id INTEGER,
                away_team_id INTEGER,
                home_score INTEGER,
                away_score INTEGER,
                winner TEXT,
                score_fulltime_home INTEGER,
                score_fulltime_away INTEGER,
                score_halftime_home INTEGER,
                score_halftime_away INTEGER,
                FOREIGN KEY (competition_id) REFERENCES competitions (id),
                FOREIGN KEY (season_id) REFERENCES seasons (id),
                FOREIGN KEY (home_team_id) REFERENCES teams (id),
                FOREIGN KEY (away_team_id) REFERENCES teams (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def insert_area(self, area_data: Dict) -> int:
        """Insertar o actualizar un área"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO areas (id, name, code, flag)
            VALUES (?, ?, ?, ?)
        ''', (
            area_data.get('id'),
            area_data.get('name'),
            area_data.get('code'),
            area_data.get('flag')
        ))
        
        conn.commit()
        conn.close()
        return area_data.get('id')
    
    def insert_competition(self, comp_data: Dict) -> int:
        """Insertar o actualizar una competición"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Insertar área primero
        if 'area' in comp_data:
            self.insert_area(comp_data['area'])
        
        current_season = comp_data.get('currentSeason', {})
        
        cursor.execute('''
            INSERT OR REPLACE INTO competitions 
            (id, area_id, name, code, type, emblem, plan, current_season_id, 
             number_of_available_seasons, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            comp_data.get('id'),
            comp_data.get('area', {}).get('id'),
            comp_data.get('name'),
            comp_data.get('code'),
            comp_data.get('type'),
            comp_data.get('emblem'),
            comp_data.get('plan'),
            current_season.get('id'),
            comp_data.get('numberOfAvailableSeasons'),
            comp_data.get('lastUpdated')
        ))
        
        # Insertar temporada actual si existe
        if current_season:
            self.insert_season(current_season.get('id'), comp_data.get('id'), current_season)
        
        conn.commit()
        conn.close()
        return comp_data.get('id')
    
    def insert_season(self, season_id: int, competition_id: int, season_data: Dict):
        """Insertar o actualizar una temporada"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        winner_id = season_data.get('winner', {}).get('id') if season_data.get('winner') else None
        
        cursor.execute('''
            INSERT OR REPLACE INTO seasons 
            (id, competition_id, start_date, end_date, current_matchday, winner_id)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            season_id,
            competition_id,
            season_data.get('startDate'),
            season_data.get('endDate'),
            season_data.get('currentMatchday'),
            winner_id
        ))
        
        conn.commit()
        conn.close()
    
    def insert_team(self, team_data: Dict) -> int:
        """Insertar o actualizar un equipo"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO teams 
            (id, name, short_name, tla, crest, address, website, founded, club_colors, venue, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            team_data.get('id'),
            team_data.get('name'),
            team_data.get('shortName'),
            team_data.get('tla'),
            team_data.get('crest'),
            team_data.get('address'),
            team_data.get('website'),
            team_data.get('founded'),
            team_data.get('clubColors'),
            team_data.get('venue'),
            team_data.get('lastUpdated')
        ))
        
        conn.commit()
        conn.close()
        return team_data.get('id')
    
    def insert_match(self, match_data: Dict):
        """Insertar o actualizar un partido"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        score = match_data.get('score', {})
        full_time = score.get('fullTime', {})
        half_time = score.get('halfTime', {})
        
        cursor.execute('''
            INSERT OR REPLACE INTO matches 
            (id, competition_id, season_id, utc_date, status, matchday, 
             home_team_id, away_team_id, home_score, away_score, winner,
             score_fulltime_home, score_fulltime_away, score_halftime_home, score_halftime_away)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            match_data.get('id'),
            match_data.get('competition', {}).get('id'),
            match_data.get('season', {}).get('id'),
            match_data.get('utcDate'),
            match_data.get('status'),
            match_data.get('matchday'),
            match_data.get('homeTeam', {}).get('id'),
            match_data.get('awayTeam', {}).get('id'),
            match_data.get('score', {}).get('fullTime', {}).get('home'),
            match_data.get('score', {}).get('fullTime', {}).get('away'),
            match_data.get('score', {}).get('winner'),
            full_time.get('home'),
            full_time.get('away'),
            half_time.get('home'),
            half_time.get('away')
        ))
        
        conn.commit()
        conn.close()
    
    def get_competitions(self) -> List[Dict]:
        """Obtener todas las competiciones"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT c.*, a.name as area_name, a.code as area_code
            FROM competitions c
            LEFT JOIN areas a ON c.area_id = a.id
            ORDER BY c.name
        ''')
        
        competitions = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return competitions
    
    def get_teams_by_competition(self, competition_id: int) -> List[Dict]:
        """Obtener equipos de una competición"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Esta es una consulta simplificada - en realidad necesitaríamos una tabla de competicion_equipos
        cursor.execute('''
            SELECT DISTINCT t.* 
            FROM teams t
            INNER JOIN matches m ON (t.id = m.home_team_id OR t.id = m.away_team_id)
            WHERE m.competition_id = ?
            ORDER BY t.name
        ''', (competition_id,))
        
        teams = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return teams
    
    def get_matches_by_competition(self, competition_id: int, season_id: Optional[int] = None) -> List[Dict]:
        """Obtener partidos de una competición"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = '''
            SELECT m.*, 
                   ht.name as home_team_name, ht.short_name as home_team_short,
                   at.name as away_team_name, at.short_name as away_team_short
            FROM matches m
            LEFT JOIN teams ht ON m.home_team_id = ht.id
            LEFT JOIN teams at ON m.away_team_id = at.id
            WHERE m.competition_id = ?
        '''
        params = [competition_id]
        
        if season_id:
            query += ' AND m.season_id = ?'
            params.append(season_id)
        
        query += ' ORDER BY m.utc_date DESC'
        
        cursor.execute(query, params)
        matches = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return matches
    
    def get_team_stats(self, team_id: int, competition_id: Optional[int] = None) -> Dict:
        """Obtener estadísticas de un equipo"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                COUNT(*) as total_matches,
                SUM(CASE WHEN home_score > away_score AND home_team_id = ? THEN 1 
                         WHEN away_score > home_score AND away_team_id = ? THEN 1 ELSE 0 END) as wins,
                SUM(CASE WHEN home_score = away_score THEN 1 ELSE 0 END) as draws,
                SUM(CASE WHEN home_score < away_score AND home_team_id = ? THEN 1 
                         WHEN away_score < home_score AND away_team_id = ? THEN 1 ELSE 0 END) as losses,
                SUM(CASE WHEN home_team_id = ? THEN home_score ELSE away_score END) as goals_for,
                SUM(CASE WHEN home_team_id = ? THEN away_score ELSE home_score END) as goals_against
            FROM matches 
            WHERE (home_team_id = ? OR away_team_id = ?)
            AND status = 'FINISHED'
        '''
        params = [team_id] * 8
        
        if competition_id:
            query += ' AND competition_id = ?'
            params.append(competition_id)
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        
        stats = {
            'total_matches': result[0] or 0,
            'wins': result[1] or 0,
            'draws': result[2] or 0,
            'losses': result[3] or 0,
            'goals_for': result[4] or 0,
            'goals_against': result[5] or 0,
            'goal_difference': (result[4] or 0) - (result[5] or 0),
            'points': ((result[1] or 0) * 3) + (result[2] or 0)
        }
        
        conn.close()
        return stats

if __name__ == "__main__":
    # Probar la base de datos
    db = FootballDatabase()
    print("Base de datos inicializada correctamente")
    
    competitions = db.get_competitions()
    print(f"Competiciones en la base de datos: {len(competitions)}")
