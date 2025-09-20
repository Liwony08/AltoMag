from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime, timedelta
import json
import os
from services.climate_service import ClimateService
from services.map_service import MapService
from services.report_service import ReportService
from services.alert_service import AlertService
from database.db_manager import DatabaseManager

# Configuración de la aplicación Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = 'clima_alto_magdalena_2025'
app.config['DEBUG'] = True

# Inicialización de servicios
db_manager = DatabaseManager()
climate_service = ClimateService(db_manager)
map_service = MapService(db_manager)
report_service = ReportService(db_manager)
alert_service = AlertService(db_manager)

# Datos de los municipios del Alto Magdalena
MUNICIPIOS = [
    {"nombre": "Girardot", "lat": 4.3017, "lng": -74.8067, "codigo": "25307"},
    {"nombre": "Flandes", "lat": 4.2897, "lng": -74.8133, "codigo": "25258"}, 
    {"nombre": "Ricaurte", "lat": 4.2947, "lng": -74.7647, "codigo": "25594"},
    {"nombre": "Agua de Dios", "lat": 4.3747, "lng": -74.6597, "codigo": "25001"},
    {"nombre": "Nilo", "lat": 4.3247, "lng": -74.6197, "codigo": "25486"},
    {"nombre": "Nariño", "lat": 4.4547, "lng": -74.6997, "codigo": "25473"}
]

@app.route('/')
def index():
    """Página principal del sistema"""
    try:
        # Obtener datos climáticos recientes
        datos_recientes = climate_service.obtener_datos_recientes()
        
        # Obtener alertas activas
        alertas_activas = alert_service.obtener_alertas_activas()
        
        return render_template('index.html', 
                             municipios=MUNICIPIOS,
                             datos_recientes=datos_recientes,
                             alertas_activas=alertas_activas)
    except Exception as e:
        print(f"Error en página principal: {e}")
        return render_template('index.html', municipios=MUNICIPIOS)

@app.route('/mapa')
def mapa():
    """Página de mapas interactivos"""
    return render_template('mapa.html', municipios=MUNICIPIOS)

@app.route('/datos-climaticos')
def datos_climaticos():
    """Página de análisis de datos climáticos"""
    return render_template('datos_climaticos.html', municipios=MUNICIPIOS)

@app.route('/reportes')
def reportes():
    """Página de reportes y estadísticas"""
    reportes_disponibles = report_service.obtener_reportes_disponibles()
    return render_template('reportes.html', 
                         municipios=MUNICIPIOS,
                         reportes=reportes_disponibles)

@app.route('/alertas')
def alertas():
    """Página de configuración de alertas"""
    alertas_configuradas = alert_service.obtener_alertas_configuradas()
    return render_template('alertas.html', 
                         municipios=MUNICIPIOS,
                         alertas=alertas_configuradas)

# API Endpoints

@app.route('/api/clima/<municipio_codigo>')
def api_clima_municipio(municipio_codigo):
    """API para obtener datos climáticos de un municipio específico"""
    try:
        datos = climate_service.obtener_datos_municipio(municipio_codigo)
        return jsonify({
            'success': True,
            'data': datos
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/mapa/vegetacion')
def api_mapa_vegetacion():
    """API para obtener datos de cambios en vegetación"""
    try:
        fecha_inicio = request.args.get('fecha_inicio')
        fecha_fin = request.args.get('fecha_fin')
        
        datos_vegetacion = map_service.obtener_cambios_vegetacion(fecha_inicio, fecha_fin)
        return jsonify({
            'success': True,
            'data': datos_vegetacion
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/generar-reporte', methods=['POST'])
def api_generar_reporte():
    """API para generar reportes PDF"""
    try:
        datos = request.get_json()
        tipo_reporte = datos.get('tipo', 'mensual')
        municipio = datos.get('municipio', 'todos')
        fecha_inicio = datos.get('fecha_inicio')
        fecha_fin = datos.get('fecha_fin')
        
        archivo_pdf = report_service.generar_reporte(
            tipo_reporte, municipio, fecha_inicio, fecha_fin
        )
        
        return send_file(archivo_pdf, 
                        as_attachment=True,
                        download_name=f'reporte_climatico_{tipo_reporte}.pdf',
                        mimetype='application/pdf')
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/configurar-alerta', methods=['POST'])
def api_configurar_alerta():
    """API para configurar nuevas alertas"""
    try:
        datos = request.get_json()
        
        alerta_id = alert_service.crear_alerta(
            municipio=datos.get('municipio'),
            tipo_evento=datos.get('tipo_evento'),
            umbral=datos.get('umbral'),
            email=datos.get('email'),
            activa=True
        )
        
        return jsonify({
            'success': True,
            'alerta_id': alerta_id,
            'mensaje': 'Alerta configurada exitosamente'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/estadisticas/<municipio_codigo>')
def api_estadisticas(municipio_codigo):
    """API para obtener estadísticas climáticas históricas"""
    try:
        periodo = request.args.get('periodo', '30')  # días
        
        estadisticas = climate_service.obtener_estadisticas_historicas(
            municipio_codigo, int(periodo)
        )
        
        return jsonify({
            'success': True,
            'data': estadisticas
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/predicciones/<municipio_codigo>')
def api_predicciones(municipio_codigo):
    """API para obtener predicciones climáticas"""
    try:
        dias = request.args.get('dias', '7')  # días hacia adelante
        
        predicciones = climate_service.obtener_predicciones(
            municipio_codigo, int(dias)
        )
        
        return jsonify({
            'success': True,
            'data': predicciones
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Manejo de errores
@app.errorhandler(404)
def error_404(error):
    return render_template('error.html', 
                         error_code=404,
                         error_message="Página no encontrada"), 404

@app.errorhandler(500)
def error_500(error):
    return render_template('error.html',
                         error_code=500,
                         error_message="Error interno del servidor"), 500

# Función para inicializar datos de ejemplo
def inicializar_datos_ejemplo():
    """Inicializa la base de datos con datos de ejemplo"""
    try:
        print("Inicializando datos de ejemplo...")
        
        # Insertar datos climáticos simulados para cada municipio
        for municipio in MUNICIPIOS:
            climate_service.insertar_datos_ejemplo(municipio)
        
        # Crear alertas de ejemplo
        # Crear algunas alertas de ejemplo
        print("Configurando alertas de ejemplo...")
        
        # Configurar umbrales de alertas para cada municipio
        municipios = db_manager.obtener_municipios()
        for municipio in municipios:
            alert_service.configurar_alerta('temperatura_alta', municipio['codigo'], 35.0)
            alert_service.configurar_alerta('lluvia_intensa', municipio['codigo'], 50.0)
        
        print("Datos de ejemplo inicializados correctamente")
    except Exception as e:
        print(f"Error inicializando datos de ejemplo: {e}")

if __name__ == '__main__':
    # Inicializar base de datos y datos de ejemplo
    inicializar_datos_ejemplo()
    
    # Ejecutar aplicación
    print("🌱 Iniciando Sistema de Monitoreo Climático del Alto Magdalena...")
    print("🔗 Accede a: http://localhost:5000")
    print("📧 Usuario demo: admin@clima.gov.co")
    print("🔑 Contraseña: admin123")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
