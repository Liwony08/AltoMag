# 🌍 Sistema de Monitoreo Climático - Alto Magdalena

## 📋 Descripción del Proyecto

Sistema web para el monitoreo y análisis de cambios climáticos en la región del Alto Magdalena, Colombia. Este proyecto analiza las variaciones ambientales en los municipios de **Girardot, Flandes, Ricaurte, Agua de Dios, Nilo y Nariño** durante el período 2019-2024.

### 🎯 Objetivos

- **Objetivo General**: Desarrollar un sistema web integral para el monitoreo y análisis de cambios climáticos en la región del Alto Magdalena
- **Objetivos Específicos**:
  - Recopilar y analizar datos climáticos históricos y en tiempo real
  - Visualizar cambios en la vegetación mediante análisis de imágenes satelitales
  - Generar alertas automáticas ante condiciones climáticas extremas
  - Producir reportes personalizados en PDF para la toma de decisiones
  - Facilitar el acceso a información climática para planificación territorial

## 🏗️ Arquitectura del Sistema

### Metodología de Desarrollo
- **Framework**: RUP (Rational Unified Process)
- **Patrón de Arquitectura**: MVC (Modelo-Vista-Controlador)
- **Base de Datos**: SQLite para desarrollo, escalable a PostgreSQL

### Tecnologías Utilizadas

#### Backend
- **Python 3.13+**
- **Flask 2.3.3** - Framework web
- **SQLite** - Base de datos
- **ReportLab** - Generación de PDFs
- **Pandas & NumPy** - Análisis de datos

#### Frontend
- **HTML5 + CSS3**
- **JavaScript ES6**
- **Bootstrap 5.3** - Framework UI
- **Leaflet.js** - Mapas interactivos
- **Chart.js** - Visualización de datos

#### APIs Externas
- **OpenWeatherMap** - Datos climáticos actuales
- **NASA Earth Data** - Imágenes satelitales
- **OpenStreetMap** - Cartografía base

## 🚀 Instalación y Configuración

### Prerrequisitos
```bash
- Python 3.8 o superior
- Git
- Navegador web moderno
```

### Instalación Rápida

1. **Clonar el repositorio**
```bash
git clone https://github.com/usuario/MonitoreoClimaticoAltoMagdalena.git
cd MonitoreoClimaticoAltoMagdalena
```

2. **Crear entorno virtual**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Ejecutar la aplicación**
```bash
cd src
python app.py
```

5. **Acceder al sistema**
- URL: http://localhost:5000
- Usuario demo: admin@clima.gov.co
- Contraseña: admin123

## 📊 Funcionalidades Principales

### 🌡️ Monitoreo Climático
- Recopilación automática de datos meteorológicos
- Análisis de tendencias históricas
- Visualización en tiempo real

### 🗺️ Mapa Interactivo
- Visualización geoespacial de datos climáticos
- Capas temáticas configurables
- Análisis de cambios en la vegetación

### 📊 Análisis de Datos
- Gráficos estadísticos interactivos
- Comparativas entre municipios
- Identificación de patrones climáticos

### 🚨 Sistema de Alertas
- Alertas automáticas por email
- Configuración de umbrales personalizados
- Notificaciones en tiempo real

### 📄 Generación de Reportes
- Reportes en PDF personalizables
- Análisis por períodos (mensual, trimestral, anual)
- Exportación de datos estadísticos

## 🏛️ Estructura del Proyecto

```
MonitoreoClimaticoAltoMagdalena/
├── src/
│   ├── app.py                 # Aplicación principal Flask
│   ├── database/
│   │   ├── __init__.py
│   │   └── db_manager.py      # Gestor de base de datos
│   ├── services/
│   │   ├── __init__.py
│   │   ├── climate_service.py  # Servicio de datos climáticos
│   │   ├── map_service.py     # Servicio de mapas
│   │   ├── report_service.py  # Generación de reportes
│   │   └── alert_service.py   # Sistema de alertas
│   ├── templates/
│   │   ├── index.html         # Página principal
│   │   ├── mapa.html          # Mapa interactivo
│   │   ├── datos_climaticos.html
│   │   ├── reportes.html
│   │   └── alertas.html
│   └── static/
│       ├── css/
│       │   └── style.css
│       └── js/
│           ├── dashboard.js
│           └── mapa.js
├── documentacion/             # Documentación del proyecto
├── diagramas/                # Diagramas de arquitectura
├── tests/                    # Pruebas unitarias
├── requirements.txt          # Dependencias Python
└── README.md                 # Este archivo
```

## 🌍 Municipios Monitoreados

El sistema monitorea los siguientes municipios del Alto Magdalena:

| Municipio | Código | Coordenadas |
|-----------|--------|-------------|
| Girardot | GIR | 4.2962°N, 74.8064°W |
| Flandes | FLA | 4.2926°N, 74.8141°W |
| Ricaurte | RIC | 4.2774°N, 74.7644°W |
| Agua de Dios | AGU | 4.3761°N, 74.6744°W |
| Nilo | NIL | 4.3197°N, 74.6058°W |
| Nariño | NAR | 4.4506°N, 74.6958°W |

## 📈 APIs y Endpoints

### Endpoints Principales
- `GET /` - Página principal del dashboard
- `GET /api/dashboard` - Datos del dashboard
- `GET /api/clima/:municipio` - Datos climáticos por municipio
- `GET /api/mapa/datos` - Datos para visualización en mapa
- `POST /api/reportes/generar` - Generar reporte PDF
- `GET /api/alertas/activas` - Alertas activas

### Respuesta API Ejemplo
```json
{
  "success": true,
  "data": {
    "municipio": "Girardot",
    "temperatura": 28.5,
    "humedad": 72,
    "precipitacion": 0.0,
    "fecha": "2025-01-11T10:30:00"
  }
}
```

## 🧪 Pruebas

```bash
# Ejecutar pruebas unitarias
python -m pytest tests/

# Ejecutar con cobertura
python -m pytest --cov=src tests/
```

## 📚 Documentación Adicional

- [Manual de Usuario](documentacion/Manual_Usuario.md)
- [Guía de Desarrollo](documentacion/Guia_Desarrollo.md)
- [API Documentation](documentacion/API_Documentation.md)
- [Diagramas de Arquitectura](diagramas/)

## 🤝 Contribuciones

Este es un proyecto académico desarrollado siguiendo la metodología RUP. Las contribuciones son bienvenidas siguiendo estas pautas:

1. Fork del repositorio
2. Crear rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver [LICENSE](LICENSE) para más detalles.

## 👥 Autores

- **Desarrollador Principal** - Proyecto Académico RUP
- **Institución** - Universidad/Institución Educativa
- **Año** - 2025

## 🙏 Agradecimientos

- Instituto de Hidrología, Meteorología y Estudios Ambientales (IDEAM)
- Gobernación de Cundinamarca
- Municipios participantes del Alto Magdalena
- Comunidad científica y académica

## 📞 Soporte

Para soporte técnico o preguntas sobre el proyecto:

- **Email**: soporte@climaaltomagdalena.gov.co
- **Documentación**: [Wiki del Proyecto](https://github.com/usuario/MonitoreoClimaticoAltoMagdalena/wiki)
- **Issues**: [GitHub Issues](https://github.com/usuario/MonitoreoClimaticoAltoMagdalena/issues)

---

**Nota**: Este sistema está diseñado para fines educativos y de investigación. Para uso en producción, se recomienda configurar servidores robustos y implementar medidas de seguridad adicionales.

## 🔄 Actualizaciones Recientes

### v1.0.0 (2025-01-11)
- ✅ Implementación inicial del sistema
- ✅ Dashboard interactivo con métricas en tiempo real
- ✅ Mapa interactivo con visualización de datos climáticos
- ✅ Sistema de alertas automáticas
- ✅ Generación de reportes PDF
- ✅ Base de datos SQLite con esquema completo
- ✅ API RESTful para integración externa
- ✅ Interfaz responsive con Bootstrap 5

### Próximas Características
- 🔄 Integración con APIs climáticas reales
- 🔄 Análisis predictivo con machine learning
- 🔄 Aplicación móvil complementaria
- 🔄 Dashboard de administración avanzado
