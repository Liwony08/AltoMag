import json
import math
from datetime import datetime, timedelta
import random

class MapService:
    """
    Servicio para gestionar mapas y datos geoespaciales
    """
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    def obtener_cambios_vegetacion(self, fecha_inicio=None, fecha_fin=None):
        """Obtiene datos de cambios en vegetación para visualización en mapas"""
        try:
            if not fecha_inicio:
                fecha_inicio = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')
            if not fecha_fin:
                fecha_fin = datetime.now().strftime('%Y-%m-%d')
            
            # Obtener datos de vegetación de la base de datos
            cambios_vegetacion = self.db_manager.obtener_cambios_vegetacion(
                fecha_inicio=fecha_inicio,
                fecha_fin=fecha_fin
            )
            
            # Si no hay datos, generar datos simulados
            if not cambios_vegetacion:
                cambios_vegetacion = self._generar_datos_vegetacion_simulados()
            
            # Formatear datos para visualización en mapa
            datos_mapa = []
            for cambio in cambios_vegetacion:
                dato_mapa = {
                    'municipio': cambio.get('municipio_nombre', 'Desconocido'),
                    'municipio_codigo': cambio.get('municipio_codigo'),
                    'fecha_analisis': cambio.get('fecha_analisis'),
                    'area_total': cambio.get('area_total', 0),
                    'area_deforestada': cambio.get('area_deforestada', 0),
                    'area_reforestada': cambio.get('area_reforestada', 0),
                    'cambio_neto': cambio.get('area_reforestada', 0) - cambio.get('area_deforestada', 0),
                    'porcentaje_cambio': cambio.get('cambio_porcentual', 0),
                    'coordenadas': cambio.get('coordenadas_cambios', []),
                    'indice_vegetacion': cambio.get('indice_vegetacion', 0.5)
                }
                datos_mapa.append(dato_mapa)
            
            return {
                'periodo': {
                    'fecha_inicio': fecha_inicio,
                    'fecha_fin': fecha_fin
                },
                'total_registros': len(datos_mapa),
                'cambios_vegetacion': datos_mapa
            }
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error obteniendo cambios vegetación: {str(e)}', 'MapService')
            raise e
    
    def _generar_datos_vegetacion_simulados(self):
        """Genera datos simulados de cambios de vegetación"""
        municipios = self.db_manager.obtener_municipios()
        datos_simulados = []
        
        for municipio in municipios:
            # Generar datos para los últimos 3 meses
            for i in range(3):
                fecha_analisis = datetime.now() - timedelta(days=30 * i)
                
                # Simular cambios de vegetación
                area_total = random.uniform(5000, 15000)  # hectáreas
                area_deforestada = random.uniform(10, 200)  # hectáreas deforestadas
                area_reforestada = random.uniform(5, 150)   # hectáreas reforestadas
                
                cambio_neto = area_reforestada - area_deforestada
                cambio_porcentual = (cambio_neto / area_total) * 100
                
                # Generar coordenadas simuladas de cambios
                coordenadas_cambios = self._generar_coordenadas_cambios(municipio)
                
                # Calcular índice de vegetación (NDVI simulado)
                indice_vegetacion = random.uniform(0.3, 0.8)
                
                # Insertar en base de datos
                self.db_manager.insertar_dato_vegetacion(
                    municipio_codigo=municipio['codigo'],
                    fecha=fecha_analisis.strftime('%Y-%m-%d'),
                    area_total=area_total,
                    area_deforestada=area_deforestada,
                    area_reforestada=area_reforestada,
                    indice_veg=indice_vegetacion,
                    cambio_porc=cambio_porcentual,
                    coordenadas=coordenadas_cambios
                )
                
                datos_simulados.append({
                    'municipio_nombre': municipio['nombre'],
                    'municipio_codigo': municipio['codigo'],
                    'fecha_analisis': fecha_analisis.strftime('%Y-%m-%d'),
                    'area_total': area_total,
                    'area_deforestada': area_deforestada,
                    'area_reforestada': area_reforestada,
                    'cambio_porcentual': cambio_porcentual,
                    'indice_vegetacion': indice_vegetacion,
                    'coordenadas_cambios': coordenadas_cambios
                })
        
        return datos_simulados
    
    def _generar_coordenadas_cambios(self, municipio):
        """Genera coordenadas simuladas de áreas con cambios de vegetación"""
        lat_base = municipio['latitud']
        lng_base = municipio['longitud']
        
        # Generar entre 3 y 8 áreas de cambio
        num_areas = random.randint(3, 8)
        areas_cambio = []
        
        for i in range(num_areas):
            # Variación de ±0.02 grados (aprox. 2km)
            lat_offset = random.uniform(-0.02, 0.02)
            lng_offset = random.uniform(-0.02, 0.02)
            
            # Tipo de cambio: deforestación o reforestación
            tipo_cambio = random.choice(['deforestacion', 'reforestacion'])
            
            # Intensidad del cambio
            intensidad = random.uniform(0.1, 1.0)
            
            area = {
                'latitud': lat_base + lat_offset,
                'longitud': lng_base + lng_offset,
                'tipo': tipo_cambio,
                'intensidad': intensidad,
                'area_hectareas': random.uniform(5, 50),
                'fecha_deteccion': datetime.now().strftime('%Y-%m-%d')
            }
            
            areas_cambio.append(area)
        
        return areas_cambio
    
    def obtener_capas_mapa(self):
        """Obtiene configuración de capas disponibles para el mapa"""
        capas = {
            'base_layers': [
                {
                    'name': 'OpenStreetMap',
                    'url': 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
                    'attribution': '© OpenStreetMap contributors',
                    'default': True
                },
                {
                    'name': 'Satelital',
                    'url': 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                    'attribution': 'Esri, DigitalGlobe, GeoEye',
                    'default': False
                },
                {
                    'name': 'Terreno',
                    'url': 'https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png',
                    'attribution': 'OpenTopoMap',
                    'default': False
                }
            ],
            'overlay_layers': [
                {
                    'name': 'Cambios Vegetación',
                    'type': 'geojson',
                    'source': '/api/mapa/vegetacion',
                    'style': {
                        'color': '#ff0000',
                        'weight': 2,
                        'opacity': 0.7
                    }
                },
                {
                    'name': 'Estaciones Climáticas',
                    'type': 'markers',
                    'source': '/api/mapa/estaciones',
                    'icon': 'weather-station'
                }
            ]
        }
        
        return capas
    
    def obtener_limites_municipios(self):
        """Obtiene los límites geográficos de los municipios"""
        municipios = self.db_manager.obtener_municipios()
        
        # Generar polígonos aproximados para cada municipio
        limites = []
        for municipio in municipios:
            # Crear un polígono aproximado alrededor del punto central
            poligono = self._crear_poligono_municipio(
                municipio['latitud'], 
                municipio['longitud'],
                municipio['nombre']
            )
            limites.append(poligono)
        
        return {
            'type': 'FeatureCollection',
            'features': limites
        }
    
    def _crear_poligono_municipio(self, lat_centro, lng_centro, nombre_municipio):
        """Crea un polígono aproximado para representar los límites de un municipio"""
        # Radio aproximado en grados (aprox. 10km)
        radio = 0.09
        
        # Crear polígono hexagonal aproximado
        coordenadas = []
        for i in range(7):  # 6 puntos + cerrar polígono
            angulo = (i * 60) * (3.14159 / 180)  # Convertir a radianes
            lat = lat_centro + radio * 0.7 * (1 + random.uniform(-0.3, 0.3)) * math.cos(angulo)
            lng = lng_centro + radio * (1 + random.uniform(-0.3, 0.3)) * math.sin(angulo)
            coordenadas.append([lng, lat])  # GeoJSON usa [lng, lat]
        
        return {
            'type': 'Feature',
            'properties': {
                'nombre': nombre_municipio,
                'tipo': 'limite_municipal'
            },
            'geometry': {
                'type': 'Polygon',
                'coordinates': [coordenadas]
            }
        }
    
    def obtener_puntos_monitoreo(self):
        """Obtiene ubicaciones de puntos de monitoreo climático"""
        municipios = self.db_manager.obtener_municipios()
        puntos = []
        
        for municipio in municipios:
            # Obtener datos climáticos recientes
            datos_recientes = self.db_manager.obtener_datos_climaticos(
                municipio['codigo'], limite=1
            )
            
            estado = 'activo' if datos_recientes else 'inactivo'
            ultima_lectura = datos_recientes[0]['fecha_registro'] if datos_recientes else None
            
            punto = {
                'tipo': 'estacion_climatica',
                'municipio': municipio['nombre'],
                'codigo': municipio['codigo'],
                'latitud': municipio['latitud'],
                'longitud': municipio['longitud'],
                'estado': estado,
                'ultima_lectura': ultima_lectura,
                'datos_actuales': datos_recientes[0] if datos_recientes else None
            }
            
            puntos.append(punto)
        
        return puntos
    
    def generar_mapa_calor_temperatura(self, fecha=None):
        """Genera datos para mapa de calor de temperatura"""
        if not fecha:
            fecha = datetime.now().strftime('%Y-%m-%d')
        
        municipios = self.db_manager.obtener_municipios()
        datos_calor = []
        
        for municipio in municipios:
            # Obtener datos de temperatura del día
            datos_temp = self.db_manager.obtener_datos_climaticos(
                municipio['codigo'],
                fecha,
                fecha,
                limite=24  # Últimas 24 horas
            )
            
            if datos_temp:
                # Calcular temperatura promedio del día
                temperaturas = [d['temperatura'] for d in datos_temp if d['temperatura']]
                temp_promedio = sum(temperaturas) / len(temperaturas) if temperaturas else 25
            else:
                # Temperatura simulada si no hay datos
                temp_promedio = random.uniform(22, 32)
            
            punto_calor = {
                'latitud': municipio['latitud'],
                'longitud': municipio['longitud'],
                'temperatura': temp_promedio,
                'intensidad': min(1.0, max(0.0, (temp_promedio - 20) / 15))  # Normalizar 0-1
            }
            
            datos_calor.append(punto_calor)
        
        return {
            'fecha': fecha,
            'puntos_calor': datos_calor
        }
    
    def obtener_alertas_geograficas(self):
        """Obtiene alertas climáticas con ubicación geográfica"""
        alertas_activas = self.db_manager.obtener_alertas_activas()
        alertas_geo = []
        
        for alerta in alertas_activas:
            if alerta['municipio_codigo']:
                # Obtener coordenadas del municipio
                municipios = self.db_manager.obtener_municipios()
                municipio = next((m for m in municipios if m['codigo'] == alerta['municipio_codigo']), None)
                
                if municipio:
                    alerta_geo = {
                        'id': alerta['id'],
                        'tipo': alerta['tipo_evento'],
                        'municipio': alerta['municipio_nombre'],
                        'latitud': municipio['latitud'],
                        'longitud': municipio['longitud'],
                        'nivel_urgencia': self._calcular_nivel_urgencia(alerta),
                        'descripcion': f"Alerta de {alerta['tipo_evento']} en {alerta['municipio_nombre']}",
                        'fecha_creacion': alerta['fecha_creacion']
                    }
                    alertas_geo.append(alerta_geo)
        
        return alertas_geo
    
    def _calcular_nivel_urgencia(self, alerta):
        """Calcula el nivel de urgencia de una alerta"""
        # Lógica simple para determinar urgencia
        tipo_evento = alerta['tipo_evento'].lower()
        
        if 'inundacion' in tipo_evento or 'tormenta' in tipo_evento:
            return 'alta'
        elif 'temperatura' in tipo_evento or 'viento' in tipo_evento:
            return 'media'
        else:
            return 'baja'
