# Sistema de Monitoreo Climático del Alto Magdalena
## Implementación con Metodología RUP

**Desarrollador:** Jhoan Góngora  
**Fecha:** 20 de Septiembre de 2025  
**Metodología:** RUP (Rational Unified Process)  
**Tecnologías:** Python Flask, HTML5, CSS3, JavaScript, Leaflet Maps  

---

## 📋 Descripción del Proyecto

Sistema web para monitoreo climático de la región del Alto Magdalena (Cundinamarca, Colombia), enfocado en el análisis de impactos del cambio climático durante el período 2019-2024.

### 🎯 Funcionalidades Principales

- **🗺️ Mapas Interactivos:** Visualización de imágenes satelitales recientes con análisis de cambios en vegetación
- **📊 Reportes Automáticos:** Generación de reportes mensuales y trimestrales en PDF con gráficos y estadísticas
- **🚨 Sistema de Alertas:** Notificaciones por correo electrónico sobre eventos climáticos importantes
- **📈 Análisis de Tendencias:** Monitoreo de variables climáticas (temperatura, precipitación, humedad)
- **🌱 Análisis de Vegetación:** Detección de deforestación y reforestación en tiempo real

### 🏛️ Municipios Monitoreados

1. Girardot
2. Flandes
3. Ricaurte
4. Agua de Dios
5. Nilo
6. Nariño

---

## 🚀 Instalación y Ejecución

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes Python)
- Navegador web moderno

### Instalación
```bash
# Clonar repositorio
git clone [URL_REPOSITORIO]
cd MonitoreoClimaticoAltoMagdalena

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar aplicación
python src/app.py
```

### Acceso al Sistema
- **URL:** http://localhost:5000
- **Usuario Demo:** admin@clima.gov.co
- **Contraseña:** admin123

---

## 📁 Estructura del Proyecto

```
MonitoreoClimaticoAltoMagdalena/
├── src/
│   ├── app.py                 # Aplicación principal Flask
│   ├── static/               # Archivos estáticos (CSS, JS, imágenes)
│   ├── templates/            # Plantillas HTML
│   ├── services/             # Servicios de negocio
│   └── database/             # Gestión de base de datos
├── documentacion/
│   ├── Informe_RUP_MonitoreoClimatico.md
│   ├── Manual_Usuario.md
│   └── Plan_Capacitacion.md
├── diagramas/
│   ├── arquitectura_sistema.md
│   └── diseno_base_datos.md
├── tests/
│   └── test_sistema.py
└── requirements.txt
```

---

## 🛠️ Tecnologías Utilizadas

### Backend
- **Python Flask:** Framework web ligero y flexible
- **SQLite:** Base de datos embebida para persistencia
- **ReportLab:** Generación de reportes PDF
- **SMTP:** Envío de alertas por email

### Frontend
- **HTML5/CSS3:** Estructura y diseño responsive
- **JavaScript ES6:** Interactividad y funcionalidad dinámica
- **Leaflet.js:** Mapas interactivos y visualización geoespacial
- **Chart.js:** Gráficos y visualización de datos

### APIs Integradas
- **OpenWeatherMap API:** Datos climáticos en tiempo real
- **NASA Earth Data:** Imágenes satelitales
- **OpenStreetMap:** Cartografía base

---

## 📊 Arquitectura del Sistema

### Patrón MVC (Model-View-Controller)
- **Model:** Gestión de datos climáticos y base de datos
- **View:** Interfaces web responsive y mapas interactivos
- **Controller:** Lógica de negocio y servicios web

### Servicios Principales
- **ClimateService:** Procesamiento de datos climáticos
- **MapService:** Gestión de mapas y datos geoespaciales
- **ReportService:** Generación de reportes y estadísticas
- **AlertService:** Sistema de notificaciones y alertas

---

## 🎓 Metodología RUP Aplicada

### Fase de Inicio
- Análisis de requerimientos climáticos
- Definición del alcance regional
- Identificación de stakeholders

### Fase de Elaboración
- Diseño de arquitectura web
- Modelado de datos climáticos
- Prototipado de interfaces

### Fase de Construcción
- Implementación del sistema web
- Integración de APIs climáticas
- Desarrollo de servicios de monitoreo

### Fase de Transición
- Despliegue del sistema
- Capacitación de usuarios
- Documentación completa

---

## 📈 Impacto Esperado

### Para Investigadores
- Acceso centralizado a datos climáticos históricos
- Herramientas de análisis y visualización avanzadas
- Reportes automatizados para investigación

### Para Autoridades Locales
- Información en tiempo real para toma de decisiones
- Alertas tempranas sobre eventos climáticos
- Datos para planificación territorial

### Para Comunidades
- Concienciación sobre cambio climático local
- Información accesible sobre condiciones ambientales
- Participación en monitoreo ciudadano

---

## 🔗 Enlaces de Interés

- **Repositorio GitHub:** [URL_A_COMPLETAR]
- **Documentación Técnica:** `/documentacion/`
- **Manual de Usuario:** `/documentacion/Manual_Usuario.md`
- **Plan de Capacitación:** `/documentacion/Plan_Capacitacion.md`

---

## 📞 Soporte y Contacto

**Desarrollador:** Jhoan Góngora  
**Email:** [email_del_desarrollador]  
**Metodología:** RUP (Rational Unified Process)  
**Institución:** [Nombre_de_la_Institución]

---

**🌱 Comprometidos con el monitoreo climático del Alto Magdalena para un futuro sostenible**
