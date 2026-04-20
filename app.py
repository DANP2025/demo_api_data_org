import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
from datetime import datetime, timedelta
import os

from database import FootballDatabase

# Configuración de la página
st.set_page_config(
    page_title="Dashboard Fútbol Argentino",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Título principal
st.title("⚽ Dashboard de Fútbol Argentino")
st.markdown("---")

# Inicializar base de datos
@st.cache_resource
def init_database():
    return FootballDatabase()

# Funciones para obtener datos
@st.cache_data(ttl=300)  # Cache por 5 minutos
def get_competitions():
    db = FootballDatabase()
    return pd.DataFrame(db.get_competitions())

@st.cache_data(ttl=300)
def get_teams_by_competition(competition_id):
    db = FootballDatabase()
    return pd.DataFrame(db.get_teams_by_competition(competition_id))

@st.cache_data(ttl=300)
def get_matches_by_competition(competition_id, season_id=None):
    db = FootballDatabase()
    return pd.DataFrame(db.get_matches_by_competition(competition_id, season_id))

@st.cache_data(ttl=300)
def get_team_stats(team_id, competition_id=None):
    db = FootballDatabase()
    return db.get_team_stats(team_id, competition_id)

# Sidebar para filtros
st.sidebar.header("Filtros")

# Obtener competiciones
try:
    competitions_df = get_competitions()
    
    if competitions_df.empty:
        st.error("No hay datos cargados en la base de datos. Por favor, ejecute primero el script de carga de datos.")
        st.stop()
    
    # Selector de competición
    competition_options = competitions_df[['id', 'name']].drop_duplicates()
    selected_competition = st.sidebar.selectbox(
        "Seleccionar Competición",
        options=competition_options['id'],
        format_func=lambda x: competition_options[competition_options['id'] == x]['name'].iloc[0],
        index=0
    )
    
    # Obtener información de la competición seleccionada
    comp_info = competitions_df[competitions_df['id'] == selected_competition].iloc[0]
    st.sidebar.markdown(f"**Tipo:** {comp_info['type']}")
    st.sidebar.markdown(f"**Plan:** {comp_info['plan']}")
    
    # Obtener equipos de la competición
    teams_df = get_teams_by_competition(selected_competition)
    
    if not teams_df.empty:
        # Selector de equipo
        team_options = teams_df[['id', 'name']].drop_duplicates()
        selected_team = st.sidebar.selectbox(
            "Seleccionar Equipo (opcional)",
            options=[None] + team_options['id'].tolist(),
            format_func=lambda x: "Todos los equipos" if x is None else team_options[team_options['id'] == x]['name'].iloc[0],
            index=0
        )
    else:
        selected_team = None
        st.sidebar.warning("No hay equipos disponibles para esta competición")
    
    # Filtros adicionales
    st.sidebar.subheader("Filtros de Partidos")
    
    # Obtener partidos
    matches_df = get_matches_by_competition(selected_competition)
    
    if not matches_df.empty:
        # Filtro de estado
        status_options = ['Todos'] + matches_df['status'].unique().tolist()
        selected_status = st.sidebar.selectbox("Estado del Partido", status_options)
        
        # Filtro de fecha
        if 'utc_date' in matches_df.columns:
            matches_df['utc_date'] = pd.to_datetime(matches_df['utc_date'])
            min_date = matches_df['utc_date'].min().date()
            max_date = matches_df['utc_date'].max().date()
            
            date_range = st.sidebar.date_input(
                "Rango de Fechas",
                value=[min_date, max_date],
                min_value=min_date,
                max_value=max_date
            )
        else:
            date_range = None
        
        # Filtro de jornada
        if 'matchday' in matches_df.columns:
            matchday_options = ['Todas'] + sorted(matches_df['matchday'].dropna().unique().astype(int).tolist())
            selected_matchday = st.sidebar.selectbox("Jornada", matchday_options)
        else:
            selected_matchday = 'Todas'
    
except Exception as e:
    st.error(f"Error al cargar los datos: {str(e)}")
    st.stop()

# Contenido principal
col1, col2 = st.columns([2, 1])

with col1:
    st.header("📊 Estadísticas Generales")
    
    if not matches_df.empty:
        # Aplicar filtros
        filtered_matches = matches_df.copy()
        
        # Filtro de estado
        if selected_status != 'Todos':
            filtered_matches = filtered_matches[filtered_matches['status'] == selected_status]
        
        # Filtro de equipo
        if selected_team:
            filtered_matches = filtered_matches[
                (filtered_matches['home_team_id'] == selected_team) | 
                (filtered_matches['away_team_id'] == selected_team)
            ]
        
        # Filtro de fecha
        if date_range and len(date_range) == 2:
            start_date, end_date = date_range
            filtered_matches = filtered_matches[
                (filtered_matches['utc_date'].dt.date >= start_date) & 
                (filtered_matches['utc_date'].dt.date <= end_date)
            ]
        
        # Filtro de jornada
        if selected_matchday != 'Todas':
            filtered_matches = filtered_matches[filtered_matches['matchday'] == selected_matchday]
        
        # Métricas principales
        total_matches = len(filtered_matches)
        finished_matches = len(filtered_matches[filtered_matches['status'] == 'FINISHED'])
        
        # Crear métricas
        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
        
        with metric_col1:
            st.metric("Total Partidos", total_matches)
        
        with metric_col2:
            st.metric("Partidos Jugados", finished_matches)
        
        with metric_col3:
            if finished_matches > 0:
                avg_goals = filtered_matches[filtered_matches['status'] == 'FINISHED']['home_score'].fillna(0) + \
                           filtered_matches[filtered_matches['status'] == 'FINISHED']['away_score'].fillna(0)
                st.metric("Promedio Goles", f"{avg_goals.mean():.2f}")
            else:
                st.metric("Promedio Goles", "0.00")
        
        with metric_col4:
            unique_teams = len(set(filtered_matches['home_team_id'].tolist() + filtered_matches['away_team_id'].tolist()))
            st.metric("Equipos", unique_teams)
        
        # Gráficos
        st.subheader("📈 Visualizaciones")
        
        # Gráfico de distribución de goles
        if finished_matches > 0:
            finished_df = filtered_matches[filtered_matches['status'] == 'FINISHED'].copy()
            finished_df['total_goals'] = finished_df['home_score'].fillna(0) + finished_df['away_score'].fillna(0)
            
            fig_goals = px.histogram(
                finished_df, 
                x='total_goals', 
                nbins=10,
                title="Distribución de Goles por Partido",
                labels={'total_goals': 'Total de Goles', 'count': 'Cantidad de Partidos'}
            )
            st.plotly_chart(fig_goals, use_container_width=True)
        
        # Gráfico de resultados por jornada
        if 'matchday' in filtered_matches.columns and finished_matches > 0:
            finished_df = filtered_matches[filtered_matches['status'] == 'FINISHED'].copy()
            
            # Determinar resultados
            def get_result(row):
                if row['home_score'] > row['away_score']:
                    return 'Local'
                elif row['home_score'] < row['away_score']:
                    return 'Visitante'
                else:
                    return 'Empate'
            
            finished_df['result'] = finished_df.apply(get_result, axis=1)
            
            matchday_results = finished_df.groupby('matchday')['result'].value_counts().unstack(fill_value=0)
            
            fig_results = go.Figure()
            
            for result in ['Local', 'Visitante', 'Empate']:
                if result in matchday_results.columns:
                    fig_results.add_trace(go.Scatter(
                        x=matchday_results.index,
                        y=matchday_results[result],
                        mode='lines+markers',
                        name=result,
                        stackgroup='one'
                    ))
            
            fig_results.update_layout(
                title="Resultados por Jornada",
                xaxis_title="Jornada",
                yaxis_title="Cantidad de Partidos",
                height=400
            )
            
            st.plotly_chart(fig_results, use_container_width=True)

with col2:
    st.header("🏆 Tabla de Partidos Recientes")
    
    if not filtered_matches.empty:
        # Mostrar partidos más recientes
        recent_matches = filtered_matches.sort_values('utc_date', ascending=False).head(10)
        
        for _, match in recent_matches.iterrows():
            with st.container():
                # Formatear fecha
                match_date = pd.to_datetime(match['utc_date']).strftime('%d/%m/%Y %H:%M')
                
                # Determinar resultado
                if match['status'] == 'FINISHED':
                    home_score = int(match['home_score']) if pd.notna(match['home_score']) else 0
                    away_score = int(match['away_score']) if pd.notna(match['away_score']) else 0
                    score_text = f"{home_score} - {away_score}"
                    
                    if home_score > away_score:
                        result_color = "🟢"
                    elif home_score < away_score:
                        result_color = "🔴"
                    else:
                        result_color = "🟡"
                else:
                    score_text = match['status']
                    result_color = "⚪"
                
                st.markdown(f"""
                **{match_date}** - Jornada {match.get('matchday', 'N/A')}
                
                {result_color} **{match['home_team_name']}** {score_text} **{match['away_team_name']}**
                
                ---
                """)
    else:
        st.info("No hay partidos que coincidan con los filtros seleccionados")

# Sección de estadísticas de equipos
if selected_team and not teams_df.empty:
    st.header(f"📊 Estadísticas del Equipo: {teams_df[teams_df['id'] == selected_team]['name'].iloc[0]}")
    
    # Obtener estadísticas del equipo
    team_stats = get_team_stats(selected_team, selected_competition)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Partidos Jugados", team_stats['total_matches'])
        st.metric("Victorias", team_stats['wins'])
        st.metric("Empates", team_stats['draws'])
    
    with col2:
        st.metric("Derrotas", team_stats['losses'])
        st.metric("Goles a Favor", team_stats['goals_for'])
        st.metric("Goles en Contra", team_stats['goals_against'])
    
    with col3:
        st.metric("Diferencia de Goles", team_stats['goal_difference'])
        st.metric("Puntos", team_stats['points'])
        
        if team_stats['total_matches'] > 0:
            win_rate = (team_stats['wins'] / team_stats['total_matches']) * 100
            st.metric("% Victorias", f"{win_rate:.1f}%")

# Footer
st.markdown("---")
st.markdown("📊 Dashboard desarrollado con Streamlit | Datos de football-data.org")

# Botón para actualizar datos
if st.button("🔄 Actualizar Datos"):
    st.cache_data.clear()
    st.rerun()
