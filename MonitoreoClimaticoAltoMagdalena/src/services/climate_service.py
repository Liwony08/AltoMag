import requests
import json
from datetime import datetime, timedelta
import random
import math

class ClimateService:
    """
    Servicio para gestionar datos climáticos del Alto Magdalena
    """
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.api_key_openweather = "tu_api_key_aqui"  # Reemplazar con API key real
        self.base_url = "http://api.openweathermap.org/data/2.5"
    
    def obtener_datos_tiempo_real(self, municipio_codigo):
        """Obtiene datos climáticos en tiempo real desde API externa"""
        try:
            # Obtener coordenadas del municipio
            municipios = self.db_manager.obtener_municipios()
            municipio = next((m for m in municipios if m['codigo'] == municipio_codigo), None)
            
            if not municipio:
                raise ValueError(f"Municipio {municipio_codigo} no encontrado")
            
            # En un entorno real, aquí haríamos la llamada a la API
            # Por ahora, generamos datos simulados realistas
            datos_simulados = self._generar_datos_climaticos_simulados(municipio)
            
            # Guardar en base de datos
            self.db_manager.insertar_dato_climatico(
                municipio_codigo=municipio_codigo,
                fecha=datetime.now(),
                temperatura=datos_simulados['temperatura'],
                humedad=datos_simulados['humedad'],
                precipitacion=datos_simulados['precipitacion'],
                viento_vel=datos_simulados['viento_velocidad'],
                viento_dir=datos_simulados['viento_direccion'],
                presion=datos_simulados['presion'],
                uv=datos_simulados['indice_uv'],
                visibilidad=datos_simulados['visibilidad']
            )
            
            return datos_simulados
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error obteniendo datos tiempo real: {str(e)}', 'ClimateService')
            raise e
    
    def _generar_datos_climaticos_simulados(self, municipio):
        """Genera datos climáticos simulados pero realistas para el Alto Magdalena"""
        # Datos base típicos del Alto Magdalena
        base_temp = 28.0  # Temperatura promedio en la región
        base_humedad = 75.0  # Humedad promedio
        
        # Variaciones estacionales y diarias
        mes_actual = datetime.now().month
        hora_actual = datetime.now().hour
        
        # Ajuste por mes (clima más seco en enero-marzo, más húmedo en abril-noviembre)
        if mes_actual in [1, 2, 3]:  # Época seca
            temp_ajuste = random.uniform(2, 5)
            humedad_ajuste = random.uniform(-15, -5)
            lluvia_prob = 0.1
        elif mes_actual in [4, 5, 10, 11]:  # Transición
            temp_ajuste = random.uniform(-1, 2)
            humedad_ajuste = random.uniform(-5, 5)
            lluvia_prob = 0.3
        else:  # Época húmeda
            temp_ajuste = random.uniform(-3, 1)
            humedad_ajuste = random.uniform(5, 15)
            lluvia_prob = 0.6
        
        # Ajuste por hora del día
        if 6 <= hora_actual <= 11:  # Mañana
            temp_hora = random.uniform(-2, 0)
        elif 12 <= hora_actual <= 17:  # Tarde (más caluroso)
            temp_hora = random.uniform(2, 6)
        elif 18 <= hora_actual <= 21:  # Atardecer
            temp_hora = random.uniform(-1, 2)
        else:  # Noche/madrugada
            temp_hora = random.uniform(-5, -2)
        
        # Calcular valores finales
        temperatura = base_temp + temp_ajuste + temp_hora + random.uniform(-1, 1)
        humedad = max(30, min(100, base_humedad + humedad_ajuste + random.uniform(-10, 10)))
        
        # Precipitación (0 la mayoría del tiempo, valores altos cuando llueve)
        if random.random() < lluvia_prob:
            precipitacion = random.uniform(0.5, 15.0)  # mm/h
        else:
            precipitacion = 0.0
        
        return {
            'temperatura': round(temperatura, 1),
            'humedad': round(humedad, 1),
            'precipitacion': round(precipitacion, 1),
            'viento_velocidad': round(random.uniform(2, 12), 1),  # km/h
            'viento_direccion': random.choice(['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']),
            'presion': round(random.uniform(1010, 1020), 1),  # hPa
            'indice_uv': random.randint(6, 12),  # Alto en esta región tropical
            'visibilidad': round(random.uniform(8, 15), 1),  # km
            'municipio': municipio['nombre'],
            'fecha_hora': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def obtener_datos_municipio(self, municipio_codigo, dias=7):
        """Obtiene datos climáticos históricos de un municipio"""
        try:
            fecha_inicio = datetime.now() - timedelta(days=dias)
            datos = self.db_manager.obtener_datos_climaticos(
                municipio_codigo, 
                fecha_inicio.strftime('%Y-%m-%d'),
                datetime.now().strftime('%Y-%m-%d')
            )
            
            return {
                'municipio_codigo': municipio_codigo,
                'periodo_dias': dias,
                'total_registros': len(datos),
                'datos': datos
            }
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error obteniendo datos municipio: {str(e)}', 'ClimateService')
            raise e
    
    def obtener_datos_recientes(self):
        """Obtiene resumen de datos climáticos recientes de todos los municipios"""
        try:
            municipios = self.db_manager.obtener_municipios()
            datos_recientes = []
            
            for municipio in municipios:
                # Obtener último registro de cada municipio
                datos_municipio = self.db_manager.obtener_datos_climaticos(
                    municipio['codigo'], limite=1
                )
                
                if datos_municipio:
                    ultimo_dato = datos_municipio[0]
                    datos_recientes.append({
                        'municipio': municipio['nombre'],
                        'codigo': municipio['codigo'],
                        'temperatura': ultimo_dato.get('temperatura'),
                        'humedad': ultimo_dato.get('humedad'),
                        'precipitacion': ultimo_dato.get('precipitacion'),
                        'fecha_actualizacion': ultimo_dato.get('fecha_registro')
                    })
                else:
                    # Si no hay datos, generar datos actuales
                    datos_actuales = self.obtener_datos_tiempo_real(municipio['codigo'])
                    datos_recientes.append({
                        'municipio': municipio['nombre'],
                        'codigo': municipio['codigo'],
                        'temperatura': datos_actuales['temperatura'],
                        'humedad': datos_actuales['humedad'],
                        'precipitacion': datos_actuales['precipitacion'],
                        'fecha_actualizacion': datos_actuales['fecha_hora']
                    })
            
            return datos_recientes
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error obteniendo datos recientes: {str(e)}', 'ClimateService')
            return []
    
    def obtener_estadisticas_historicas(self, municipio_codigo, periodo_dias):
        """Calcula estadísticas históricas para un municipio"""
        try:
            fecha_inicio = datetime.now() - timedelta(days=periodo_dias)
            datos = self.db_manager.obtener_datos_climaticos(
                municipio_codigo,
                fecha_inicio.strftime('%Y-%m-%d'),
                datetime.now().strftime('%Y-%m-%d')
            )
            
            if not datos:
                return None
            
            # Calcular estadísticas
            temperaturas = [d['temperatura'] for d in datos if d['temperatura']]
            humedades = [d['humedad'] for d in datos if d['humedad']]
            precipitaciones = [d['precipitacion'] for d in datos if d['precipitacion']]
            
            estadisticas = {
                'periodo_dias': periodo_dias,
                'total_registros': len(datos),
                'temperatura': {
                    'promedio': round(sum(temperaturas) / len(temperaturas), 1) if temperaturas else 0,
                    'maxima': max(temperaturas) if temperaturas else 0,
                    'minima': min(temperaturas) if temperaturas else 0
                },
                'humedad': {
                    'promedio': round(sum(humedades) / len(humedades), 1) if humedades else 0,
                    'maxima': max(humedades) if humedades else 0,
                    'minima': min(humedades) if humedades else 0
                },
                'precipitacion': {
                    'total': round(sum(precipitaciones), 1),
                    'promedio_diario': round(sum(precipitaciones) / periodo_dias, 1) if periodo_dias > 0 else 0,
                    'dias_lluvia': len([p for p in precipitaciones if p > 0])
                }
            }
            
            return estadisticas
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error calculando estadísticas: {str(e)}', 'ClimateService')
            raise e
    
    def obtener_predicciones(self, municipio_codigo, dias_adelante):
        """Genera predicciones climáticas simples basadas en tendencias históricas"""
        try:
            # Obtener datos históricos de los últimos 30 días
            fecha_inicio = datetime.now() - timedelta(days=30)
            datos_historicos = self.db_manager.obtener_datos_climaticos(
                municipio_codigo,
                fecha_inicio.strftime('%Y-%m-%d'),
                datetime.now().strftime('%Y-%m-%d')
            )
            
            if not datos_historicos:
                return []
            
            # Calcular tendencias simples
            temperaturas = [d['temperatura'] for d in datos_historicos if d['temperatura']]
            humedades = [d['humedad'] for d in datos_historicos if d['humedad']]
            
            temp_promedio = sum(temperaturas) / len(temperaturas) if temperaturas else 28
            humedad_promedio = sum(humedades) / len(humedades) if humedades else 75
            
            predicciones = []
            
            for i in range(dias_adelante):
                fecha_prediccion = datetime.now() + timedelta(days=i+1)
                
                # Variación aleatoria dentro de rangos típicos
                temp_variacion = random.uniform(-2, 2)
                humedad_variacion = random.uniform(-10, 10)
                
                prediccion = {
                    'fecha': fecha_prediccion.strftime('%Y-%m-%d'),
                    'temperatura_min': round(temp_promedio + temp_variacion - 3, 1),
                    'temperatura_max': round(temp_promedio + temp_variacion + 5, 1),
                    'humedad': round(max(40, min(95, humedad_promedio + humedad_variacion)), 1),
                    'probabilidad_lluvia': random.randint(20, 80),
                    'descripcion': self._generar_descripcion_clima(temp_promedio + temp_variacion)
                }
                
                predicciones.append(prediccion)
            
            return predicciones
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error generando predicciones: {str(e)}', 'ClimateService')
            return []
    
    def _generar_descripcion_clima(self, temperatura):
        """Genera descripción textual del clima basada en temperatura"""
        if temperatura < 20:
            return "Fresco"
        elif temperatura < 25:
            return "Templado"
        elif temperatura < 30:
            return "Cálido"
        elif temperatura < 35:
            return "Muy cálido"
        else:
            return "Extremadamente cálido"
    
    def insertar_datos_ejemplo(self, municipio):
        """Inserta datos de ejemplo para un municipio"""
        try:
            # Generar datos de los últimos 30 días
            for i in range(30):
                fecha = datetime.now() - timedelta(days=i)
                
                # Generar 4 registros por día (cada 6 horas)
                for hora in [6, 12, 18, 24]:
                    fecha_registro = fecha.replace(hour=hora-1 if hora == 24 else hora, minute=0, second=0, microsecond=0)
                    
                    datos = self._generar_datos_climaticos_simulados(municipio)
                    
                    self.db_manager.insertar_dato_climatico(
                        municipio_codigo=municipio['codigo'],
                        fecha=fecha_registro,
                        temperatura=datos['temperatura'],
                        humedad=datos['humedad'],
                        precipitacion=datos['precipitacion'],
                        viento_vel=datos['viento_velocidad'],
                        viento_dir=datos['viento_direccion'],
                        presion=datos['presion'],
                        uv=datos['indice_uv'],
                        visibilidad=datos['visibilidad']
                    )
            
            self.db_manager.registrar_log('INFO', f'Datos de ejemplo insertados para {municipio["nombre"]}', 'ClimateService')
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error insertando datos ejemplo: {str(e)}', 'ClimateService')
            raise e
    
    def analizar_tendencias_climaticas(self, municipio_codigo, periodo_meses=12):
        """Analiza tendencias climáticas a largo plazo"""
        try:
            fecha_inicio = datetime.now() - timedelta(days=periodo_meses * 30)
            datos = self.db_manager.obtener_datos_climaticos(
                municipio_codigo,
                fecha_inicio.strftime('%Y-%m-%d'),
                datetime.now().strftime('%Y-%m-%d')
            )
            
            if len(datos) < 30:  # Necesitamos datos suficientes
                return None
            
            # Agrupar datos por mes
            datos_por_mes = {}
            for dato in datos:
                fecha = datetime.strptime(dato['fecha_registro'], '%Y-%m-%d %H:%M:%S')
                mes_key = fecha.strftime('%Y-%m')
                
                if mes_key not in datos_por_mes:
                    datos_por_mes[mes_key] = []
                datos_por_mes[mes_key].append(dato)
            
            # Calcular promedios mensuales
            tendencias = []
            for mes, registros in sorted(datos_por_mes.items()):
                temperaturas = [r['temperatura'] for r in registros if r['temperatura']]
                precipitaciones = [r['precipitacion'] for r in registros if r['precipitacion']]
                
                if temperaturas:
                    tendencia_mes = {
                        'mes': mes,
                        'temperatura_promedio': round(sum(temperaturas) / len(temperaturas), 1),
                        'precipitacion_total': round(sum(precipitaciones), 1),
                        'registros': len(registros)
                    }
                    tendencias.append(tendencia_mes)
            
            return {
                'municipio_codigo': municipio_codigo,
                'periodo_analizado': periodo_meses,
                'meses_con_datos': len(tendencias),
                'tendencias_mensuales': tendencias
            }
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error analizando tendencias: {str(e)}', 'ClimateService')
            raise e
