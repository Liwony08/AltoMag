import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime, timedelta
import os
import json

class AlertService:
    """
    Servicio para gestión de alertas climáticas y notificaciones por email
    """
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.configuracion_email = self._cargar_configuracion_email()
        self.tipos_alerta = {
            'temperatura_alta': {
                'nombre': 'Temperatura Alta',
                'umbral': 35.0,
                'descripcion': 'Temperatura superior a 35°C'
            },
            'temperatura_baja': {
                'nombre': 'Temperatura Baja',
                'descripcion': 'Temperatura inferior a 15°C',
                'umbral': 15.0
            },
            'lluvia_intensa': {
                'nombre': 'Lluvia Intensa',
                'umbral': 50.0,
                'descripcion': 'Precipitación superior a 50mm en 24h'
            },
            'humedad_alta': {
                'nombre': 'Humedad Alta',
                'umbral': 85.0,
                'descripcion': 'Humedad relativa superior al 85%'
            },
            'sequia': {
                'nombre': 'Sequía',
                'umbral': 5.0,
                'descripcion': 'Sin precipitación por más de 5 días'
            }
        }
    
    def _cargar_configuracion_email(self):
        """Carga configuración de email desde variables de entorno o config"""
        return {
            'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
            'smtp_port': int(os.getenv('SMTP_PORT', '587')),
            'email_usuario': os.getenv('EMAIL_USUARIO', 'sistema.clima@example.com'),
            'email_password': os.getenv('EMAIL_PASSWORD', 'password_default'),
            'email_remitente': os.getenv('EMAIL_REMITENTE', 'Sistema Climático Alto Magdalena'),
            'usar_tls': os.getenv('USAR_TLS', 'True').lower() == 'true'
        }
    
    def verificar_alertas_climaticas(self):
        """Verifica condiciones climáticas y genera alertas si es necesario"""
        try:
            alertas_generadas = []
            municipios = self.db_manager.obtener_municipios()
            
            for municipio in municipios:
                # Obtener datos climáticos recientes (últimas 24 horas)
                fecha_limite = (datetime.now() - timedelta(hours=24)).strftime('%Y-%m-%d %H:%M:%S')
                datos_recientes = self.db_manager.obtener_datos_climaticos_recientes(
                    municipio['codigo'], fecha_limite
                )
                
                if datos_recientes:
                    # Verificar cada tipo de alerta
                    for tipo_alerta, config in self.tipos_alerta.items():
                        alerta = self._evaluar_condicion_alerta(
                            tipo_alerta, config, datos_recientes, municipio
                        )
                        if alerta:
                            alertas_generadas.append(alerta)
            
            # Procesar alertas generadas
            for alerta in alertas_generadas:
                self._procesar_alerta(alerta)
            
            return alertas_generadas
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error verificando alertas: {str(e)}', 'AlertService')
            return []
    
    def _evaluar_condicion_alerta(self, tipo_alerta, config, datos_recientes, municipio):
        """Evalúa si se cumple la condición para generar una alerta"""
        try:
            if tipo_alerta == 'temperatura_alta':
                return self._evaluar_temperatura_alta(config, datos_recientes, municipio)
            elif tipo_alerta == 'temperatura_baja':
                return self._evaluar_temperatura_baja(config, datos_recientes, municipio)
            elif tipo_alerta == 'lluvia_intensa':
                return self._evaluar_lluvia_intensa(config, datos_recientes, municipio)
            elif tipo_alerta == 'humedad_alta':
                return self._evaluar_humedad_alta(config, datos_recientes, municipio)
            elif tipo_alerta == 'sequia':
                return self._evaluar_sequia(config, datos_recientes, municipio)
            
            return None
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error evaluando {tipo_alerta}: {str(e)}', 'AlertService')
            return None
    
    def _evaluar_temperatura_alta(self, config, datos_recientes, municipio):
        """Evalúa alerta de temperatura alta"""
        temperaturas_altas = [d for d in datos_recientes if d.get('temperatura', 0) >= config['umbral']]
        
        if len(temperaturas_altas) >= 3:  # Al menos 3 registros con temperatura alta
            temp_max = max([d['temperatura'] for d in temperaturas_altas])
            return {
                'tipo': 'temperatura_alta',
                'municipio_codigo': municipio['codigo'],
                'municipio_nombre': municipio['nombre'],
                'severidad': 'alta' if temp_max >= 38 else 'media',
                'valor': temp_max,
                'umbral': config['umbral'],
                'descripcion': f"Temperatura máxima de {temp_max}°C registrada en {municipio['nombre']}",
                'fecha_deteccion': datetime.now(),
                'datos_relacionados': len(temperaturas_altas)
            }
        return None
    
    def _evaluar_temperatura_baja(self, config, datos_recientes, municipio):
        """Evalúa alerta de temperatura baja"""
        temperaturas_bajas = [d for d in datos_recientes if d.get('temperatura', 100) <= config['umbral']]
        
        if len(temperaturas_bajas) >= 2:
            temp_min = min([d['temperatura'] for d in temperaturas_bajas])
            return {
                'tipo': 'temperatura_baja',
                'municipio_codigo': municipio['codigo'],
                'municipio_nombre': municipio['nombre'],
                'severidad': 'alta' if temp_min <= 10 else 'media',
                'valor': temp_min,
                'umbral': config['umbral'],
                'descripcion': f"Temperatura mínima de {temp_min}°C registrada en {municipio['nombre']}",
                'fecha_deteccion': datetime.now(),
                'datos_relacionados': len(temperaturas_bajas)
            }
        return None
    
    def _evaluar_lluvia_intensa(self, config, datos_recientes, municipio):
        """Evalúa alerta de lluvia intensa"""
        precipitacion_total = sum([d.get('precipitacion', 0) for d in datos_recientes])
        
        if precipitacion_total >= config['umbral']:
            return {
                'tipo': 'lluvia_intensa',
                'municipio_codigo': municipio['codigo'],
                'municipio_nombre': municipio['nombre'],
                'severidad': 'alta' if precipitacion_total >= 80 else 'media',
                'valor': precipitacion_total,
                'umbral': config['umbral'],
                'descripcion': f"Precipitación acumulada de {precipitacion_total:.1f}mm en 24h en {municipio['nombre']}",
                'fecha_deteccion': datetime.now(),
                'datos_relacionados': len([d for d in datos_recientes if d.get('precipitacion', 0) > 0])
            }
        return None
    
    def _evaluar_humedad_alta(self, config, datos_recientes, municipio):
        """Evalúa alerta de humedad alta"""
        humedades_altas = [d for d in datos_recientes if d.get('humedad', 0) >= config['umbral']]
        
        if len(humedades_altas) >= 5:  # Humedad alta sostenida
            humedad_promedio = sum([d['humedad'] for d in humedades_altas]) / len(humedades_altas)
            return {
                'tipo': 'humedad_alta',
                'municipio_codigo': municipio['codigo'],
                'municipio_nombre': municipio['nombre'],
                'severidad': 'media',
                'valor': humedad_promedio,
                'umbral': config['umbral'],
                'descripcion': f"Humedad promedio de {humedad_promedio:.1f}% sostenida en {municipio['nombre']}",
                'fecha_deteccion': datetime.now(),
                'datos_relacionados': len(humedades_altas)
            }
        return None
    
    def _evaluar_sequia(self, config, datos_recientes, municipio):
        """Evalúa alerta de sequía"""
        # Obtener datos de los últimos 7 días para evaluar sequía
        fecha_limite_sequia = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')
        datos_sequia = self.db_manager.obtener_datos_climaticos_recientes(
            municipio['codigo'], fecha_limite_sequia
        )
        
        # Verificar días sin lluvia
        dias_sin_lluvia = 0
        for i in range(7):
            fecha_dia = datetime.now() - timedelta(days=i)
            datos_dia = [d for d in datos_sequia if d.get('fecha', '').startswith(fecha_dia.strftime('%Y-%m-%d'))]
            precipitacion_dia = sum([d.get('precipitacion', 0) for d in datos_dia])
            
            if precipitacion_dia == 0:
                dias_sin_lluvia += 1
            else:
                break
        
        if dias_sin_lluvia >= config['umbral']:
            return {
                'tipo': 'sequia',
                'municipio_codigo': municipio['codigo'],
                'municipio_nombre': municipio['nombre'],
                'severidad': 'alta' if dias_sin_lluvia >= 10 else 'media',
                'valor': dias_sin_lluvia,
                'umbral': config['umbral'],
                'descripcion': f"{dias_sin_lluvia} días consecutivos sin precipitación en {municipio['nombre']}",
                'fecha_deteccion': datetime.now(),
                'datos_relacionados': dias_sin_lluvia
            }
        return None
    
    def _procesar_alerta(self, alerta):
        """Procesa una alerta generada (almacena y envía notificaciones)"""
        try:
            # Verificar si la alerta ya existe (evitar duplicados)
            alertas_existentes = self.db_manager.obtener_alertas_activas(
                alerta['municipio_codigo'], alerta['tipo']
            )
            
            if not alertas_existentes:
                # Registrar alerta en base de datos
                alerta_id = self.db_manager.registrar_alerta(
                    tipo=alerta['tipo'],
                    municipio_codigo=alerta['municipio_codigo'],
                    severidad=alerta['severidad'],
                    descripcion=alerta['descripcion'],
                    valor_detectado=alerta['valor'],
                    umbral=alerta['umbral']
                )
                
                # Enviar notificaciones por email
                self._enviar_notificacion_email(alerta, alerta_id)
                
                # Registrar log
                self.db_manager.registrar_log(
                    'INFO', 
                    f"Alerta {alerta['tipo']} generada para {alerta['municipio_nombre']}", 
                    'AlertService'
                )
                
                return alerta_id
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error procesando alerta: {str(e)}', 'AlertService')
            return None
    
    def _enviar_notificacion_email(self, alerta, alerta_id):
        """Envía notificación por email de la alerta"""
        try:
            # Obtener destinatarios configurados
            destinatarios = self._obtener_destinatarios_alerta(alerta['tipo'], alerta['severidad'])
            
            if not destinatarios:
                return False
            
            # Crear mensaje
            mensaje = self._crear_mensaje_alerta(alerta, alerta_id)
            
            # Configurar conexión SMTP
            server = smtplib.SMTP(self.configuracion_email['smtp_server'], self.configuracion_email['smtp_port'])
            
            if self.configuracion_email['usar_tls']:
                server.starttls()
            
            server.login(self.configuracion_email['email_usuario'], self.configuracion_email['email_password'])
            
            # Enviar email a cada destinatario
            for destinatario in destinatarios:
                msg = MIMEMultipart()
                msg['From'] = self.configuracion_email['email_remitente']
                msg['To'] = destinatario['email']
                msg['Subject'] = f"🌡️ ALERTA CLIMÁTICA - {alerta['municipio_nombre']}"
                
                msg.attach(MIMEText(mensaje, 'html'))
                
                texto = msg.as_string()
                server.sendmail(self.configuracion_email['email_usuario'], destinatario['email'], texto)
            
            server.quit()
            
            self.db_manager.registrar_log('INFO', f'Notificación enviada para alerta {alerta_id}', 'AlertService')
            return True
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error enviando email: {str(e)}', 'AlertService')
            return False
    
    def _obtener_destinatarios_alerta(self, tipo_alerta, severidad):
        """Obtiene destinatarios configurados para el tipo de alerta"""
        # Por defecto, devolver lista de destinatarios demo
        destinatarios_default = [
            {
                'nombre': 'Administrador Sistema',
                'email': 'admin@climaaltomagdalena.gov.co',
                'tipos_alerta': ['todos']
            },
            {
                'nombre': 'Centro Control',
                'email': 'control@climaaltomagdalena.gov.co',
                'tipos_alerta': ['temperatura_alta', 'lluvia_intensa']
            }
        ]
        
        # Filtrar destinatarios relevantes
        destinatarios_relevantes = []
        for dest in destinatarios_default:
            if 'todos' in dest['tipos_alerta'] or tipo_alerta in dest['tipos_alerta']:
                destinatarios_relevantes.append(dest)
        
        return destinatarios_relevantes
    
    def _crear_mensaje_alerta(self, alerta, alerta_id):
        """Crea mensaje HTML para la alerta"""
        severidad_color = {
            'baja': '#28a745',
            'media': '#ffc107', 
            'alta': '#dc3545'
        }
        
        color = severidad_color.get(alerta['severidad'], '#6c757d')
        
        mensaje = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: {color}; color: white; padding: 15px; border-radius: 5px; }}
                .content {{ margin: 20px 0; }}
                .details {{ background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 10px 0; }}
                .footer {{ margin-top: 30px; font-size: 12px; color: #6c757d; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h2>🚨 ALERTA CLIMÁTICA DETECTADA</h2>
                <p>Severidad: {alerta['severidad'].upper()}</p>
            </div>
            
            <div class="content">
                <h3>Detalles de la Alerta</h3>
                <div class="details">
                    <p><strong>Tipo:</strong> {self.tipos_alerta[alerta['tipo']]['nombre']}</p>
                    <p><strong>Municipio:</strong> {alerta['municipio_nombre']}</p>
                    <p><strong>Descripción:</strong> {alerta['descripcion']}</p>
                    <p><strong>Valor detectado:</strong> {alerta['valor']}</p>
                    <p><strong>Umbral configurado:</strong> {alerta['umbral']}</p>
                    <p><strong>Fecha de detección:</strong> {alerta['fecha_deteccion'].strftime('%d/%m/%Y %H:%M:%S')}</p>
                    <p><strong>ID de Alerta:</strong> {alerta_id}</p>
                </div>
                
                <h3>Recomendaciones</h3>
                <div class="details">
                    {self._obtener_recomendaciones_alerta(alerta['tipo'])}
                </div>
            </div>
            
            <div class="footer">
                <p>Este es un mensaje automático del Sistema de Monitoreo Climático Alto Magdalena.</p>
                <p>Para más información, consulte el panel de control del sistema.</p>
            </div>
        </body>
        </html>
        """
        
        return mensaje
    
    def _obtener_recomendaciones_alerta(self, tipo_alerta):
        """Obtiene recomendaciones específicas para cada tipo de alerta"""
        recomendaciones = {
            'temperatura_alta': """
                <ul>
                    <li>Mantenerse hidratado y evitar exposición prolongada al sol</li>
                    <li>Proteger cultivos sensibles al calor</li>
                    <li>Monitorear ganado y asegurar acceso a sombra y agua</li>
                    <li>Estar atento a riesgos de incendios forestales</li>
                </ul>
            """,
            'temperatura_baja': """
                <ul>
                    <li>Proteger cultivos sensibles al frío</li>
                    <li>Asegurar calefacción adecuada en viviendas</li>
                    <li>Proteger ganado del frío extremo</li>
                    <li>Revisar sistemas de agua para evitar congelamiento</li>
                </ul>
            """,
            'lluvia_intensa': """
                <ul>
                    <li>Estar alerta ante posibles inundaciones</li>
                    <li>Evitar cruzar ríos y quebradas crecidas</li>
                    <li>Revisar sistemas de drenaje</li>
                    <li>Proteger cultivos del exceso de agua</li>
                </ul>
            """,
            'humedad_alta': """
                <ul>
                    <li>Ventilación adecuada en espacios cerrados</li>
                    <li>Monitorear cultivos por posibles enfermedades fúngicas</li>
                    <li>Mantener equipos electrónicos en ambientes secos</li>
                </ul>
            """,
            'sequia': """
                <ul>
                    <li>Implementar medidas de conservación de agua</li>
                    <li>Riego prioritario para cultivos críticos</li>
                    <li>Monitoreo constante de fuentes hídricas</li>
                    <li>Preparar sistemas alternativos de agua</li>
                </ul>
            """
        }
        
        return recomendaciones.get(tipo_alerta, "<p>Consulte con especialistas locales.</p>")
    
    def configurar_alerta(self, tipo_alerta, municipio_codigo, umbral_personalizado=None, activa=True):
        """Configura parámetros específicos para una alerta"""
        try:
            configuracion = {
                'tipo_alerta': tipo_alerta,
                'municipio_codigo': municipio_codigo,
                'umbral': umbral_personalizado or self.tipos_alerta[tipo_alerta]['umbral'],
                'activa': activa,
                'fecha_configuracion': datetime.now()
            }
            
            config_id = self.db_manager.guardar_configuracion_alerta(configuracion)
            
            self.db_manager.registrar_log(
                'INFO', 
                f'Configuración de alerta {tipo_alerta} actualizada para municipio {municipio_codigo}', 
                'AlertService'
            )
            
            return config_id
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error configurando alerta: {str(e)}', 'AlertService')
            return None
    
    def obtener_alertas_activas(self, municipio_codigo=None):
        """Obtiene lista de alertas activas"""
        try:
            return self.db_manager.obtener_alertas_activas(municipio_codigo)
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error obteniendo alertas activas: {str(e)}', 'AlertService')
            return []
    
    def marcar_alerta_resuelta(self, alerta_id, comentarios=None):
        """Marca una alerta como resuelta"""
        try:
            resultado = self.db_manager.resolver_alerta(alerta_id, comentarios)
            
            if resultado:
                self.db_manager.registrar_log('INFO', f'Alerta {alerta_id} marcada como resuelta', 'AlertService')
            
            return resultado
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error resolviendo alerta: {str(e)}', 'AlertService')
            return False
    
    def obtener_estadisticas_alertas(self, fecha_inicio=None, fecha_fin=None):
        """Obtiene estadísticas de alertas generadas"""
        try:
            return self.db_manager.obtener_estadisticas_alertas(fecha_inicio, fecha_fin)
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error obteniendo estadísticas: {str(e)}', 'AlertService')
            return None
