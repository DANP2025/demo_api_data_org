# Dashboard de Fútbol Argentino

Un dashboard interactivo desarrollado con Streamlit para visualizar datos de competiciones de fútbol argentino utilizando la API de football-data.org.

## 🚀 Características

- **Datos en tiempo real** de las competiciones argentinas
- **Filtros dinámicos** por competición, equipo y fecha
- **Estadísticas detalladas** de equipos y partidos
- **Visualizaciones interactivas** con Plotly
- **Base de datos SQLite** para almacenamiento local
- **Interface responsive** y moderna

## 📋 Requisitos

- Python 3.8+
- API Key de football-data.org (gratuita)
- Las dependencias listadas en `requirements.txt`

## 🛠️ Instalación

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/DANP2025/demo_api_data_org.git
   cd demo_api_data_org
   ```

2. **Crear entorno virtual:**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar API Key:**
   
   **Opción A - Variable de entorno:**
   ```bash
   # Windows
   set FOOTBALL_API_KEY=tu_api_key_aqui
   
   # macOS/Linux
   export FOOTBALL_API_KEY=tu_api_key_aqui
   ```
   
   **Opción B - Archivo .env:**
   ```bash
   cp .env.example .env
   # Editar .env y agregar tu API key
   ```

5. **Obtener API Key:**
   - Regístrate gratis en [https://www.football-data.org/login](https://www.football-data.org/login)
   - Verifica tu email
   - Copia tu API key desde el dashboard

## 📊 Uso

### Paso 1: Cargar datos iniciales

Ejecuta el script para cargar los datos de la API:

```bash
python data_loader.py
```

Este script:
- Obtiene todas las competiciones de Argentina
- Carga los equipos de cada competición
- Descarga los partidos disponibles
- Almacena todo en la base de datos SQLite

### Paso 2: Ejecutar el dashboard

```bash
streamlit run app.py
```

El dashboard se abrirá automáticamente en tu navegador en `http://localhost:8501`

## 🎯 Funcionalidades del Dashboard

### Filtros Disponibles:
- **Selección de competición** (Primera B Nacional, Liga Profesional, etc.)
- **Selección de equipo** (opcional)
- **Filtro por estado** del partido
- **Rango de fechas**
- **Número de jornada**

### Visualizaciones:
- **Estadísticas generales** de la competición
- **Distribución de goles** por partido
- **Evolución de resultados** por jornada
- **Tabla de partidos recientes**
- **Estadísticas detalladas** por equipo

### Métricas:
- Total de partidos
- Partidos jugados
- Promedio de goles
- Número de equipos
- Estadísticas individuales por equipo (victorias, empates, derrotas, goles, puntos)

## 📁 Estructura del Proyecto

```
dashboard_futbol_arg/
├── app.py                 # Aplicación principal de Streamlit
├── api_client.py          # Cliente para interactuar con la API
├── database.py            # Gestión de la base de datos SQLite
├── data_loader.py         # Script para cargar datos iniciales
├── config.py              # Configuración de la aplicación
├── requirements.txt       # Dependencias de Python
├── football_data.db      # Base de datos SQLite (se crea automáticamente)
├── .env.example          # Ejemplo de archivo de variables de entorno
└── README.md             # Este archivo
```

## 🔄 Actualización de Datos

Para actualizar los datos con la información más reciente:

```bash
python data_loader.py
```

O desde el dashboard, haz clic en el botón "🔄 Actualizar Datos".

## 📊 Competiciones Argentinas Disponibles

- **Primera B Nacional** (ID: 2023)
- **Liga Profesional** (ID: 2024)
- **Copa Liga Profesional** (ID: 2149)
- **Supercopa Argentina** (ID: 2025)

## 🚨 Limitaciones de la API

- La API gratuita tiene un límite de 10 peticiones por minuto
- Algunos datos históricos pueden no estar disponibles
- Los datos en tiempo real pueden tener un retraso de unos minutos

## 🛠️ Solución de Problemas

### Problemas Comunes:

1. **"Error de conexión: 403 Forbidden"**
   - Verifica que tu API key sea correcta
   - Asegúrate de haber verificado tu email en football-data.org

2. **"No hay datos cargados en la base de datos"**
   - Ejecuta `python data_loader.py` primero
   - Verifica tu conexión a internet

3. **Error de importación de módulos**
   - Asegúrate de haber instalado todas las dependencias
   - Activa el entorno virtual correctamente

### Logs y Depuración:

El dashboard muestra mensajes de error detallados. Si encuentras problemas:

1. Revisa la consola donde ejecutaste `streamlit run app.py`
2. Verifica el archivo `football_data.db` se haya creado
3. Confirma tu API key esté configurada correctamente

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Si encuentras algún error o tienes sugerencias:

1. Abre un issue en el repositorio
2. Crea un fork del proyecto
3. Haz tus cambios
4. Envía un pull request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Consulta el archivo `LICENSE` para más detalles.

## 🙏 Agradecimientos

- [football-data.org](https://www.football-data.org/) por la API de datos de fútbol
- [Streamlit](https://streamlit.io/) por el framework de aplicaciones web
- [Plotly](https://plotly.com/) por las visualizaciones interactivas

---

**Desarrollado con ❤️ para los amantes del fútbol argentino**
