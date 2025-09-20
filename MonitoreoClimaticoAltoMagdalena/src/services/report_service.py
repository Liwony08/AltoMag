from reportlab.lib.pagesizes import A4, letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime, timedelta
import io
import base64
import os

class ReportService:
    """
    Servicio para generar reportes climáticos en PDF
    """
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.output_dir = "reportes_generados"
        self.ensure_output_directory()
    
    def ensure_output_directory(self):
        """Asegura que exista el directorio de reportes"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def generar_reporte(self, tipo_reporte, municipio_codigo, fecha_inicio, fecha_fin):
        """Genera un reporte PDF según los parámetros especificados"""
        try:
            # Nombre del archivo
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            municipio_nombre = self._obtener_nombre_municipio(municipio_codigo) if municipio_codigo != 'todos' else 'Todos'
            nombre_archivo = f"reporte_{tipo_reporte}_{municipio_nombre}_{timestamp}.pdf"
            ruta_archivo = os.path.join(self.output_dir, nombre_archivo)
            
            # Crear documento PDF
            doc = SimpleDocTemplate(ruta_archivo, pagesize=A4)
            elementos = []
            
            # Estilos
            estilos = getSampleStyleSheet()
            titulo_style = ParagraphStyle(
                'TituloPersonalizado',
                parent=estilos['Title'],
                fontSize=18,
                textColor=colors.darkblue,
                spaceAfter=20,
                alignment=1  # Centrado
            )
            
            # Título del reporte
            titulo = f"Reporte {tipo_reporte.title()} - Monitoreo Climático Alto Magdalena"
            elementos.append(Paragraph(titulo, titulo_style))
            elementos.append(Spacer(1, 12))
            
            # Información del reporte
            info_reporte = self._generar_info_reporte(tipo_reporte, municipio_codigo, fecha_inicio, fecha_fin)
            elementos.extend(info_reporte)
            
            # Contenido específico según tipo de reporte
            if tipo_reporte == 'mensual':
                contenido = self._generar_contenido_mensual(municipio_codigo, fecha_inicio, fecha_fin)
            elif tipo_reporte == 'trimestral':
                contenido = self._generar_contenido_trimestral(municipio_codigo, fecha_inicio, fecha_fin)
            elif tipo_reporte == 'anual':
                contenido = self._generar_contenido_anual(municipio_codigo, fecha_inicio, fecha_fin)
            else:
                contenido = self._generar_contenido_personalizado(municipio_codigo, fecha_inicio, fecha_fin)
            
            elementos.extend(contenido)
            
            # Footer
            elementos.append(Spacer(1, 30))
            footer_text = f"Generado el {datetime.now().strftime('%d/%m/%Y %H:%M:%S')} - Sistema de Monitoreo Climático Alto Magdalena"
            elementos.append(Paragraph(footer_text, estilos['Normal']))
            
            # Construir PDF
            doc.build(elementos)
            
            # Registrar reporte en base de datos
            self.db_manager.registrar_reporte(tipo_reporte, municipio_codigo, fecha_inicio, fecha_fin, ruta_archivo)
            
            return ruta_archivo
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error generando reporte: {str(e)}', 'ReportService')
            raise e
    
    def _obtener_nombre_municipio(self, municipio_codigo):
        """Obtiene el nombre del municipio por su código"""
        if municipio_codigo == 'todos':
            return 'Todos los Municipios'
        
        municipios = self.db_manager.obtener_municipios()
        municipio = next((m for m in municipios if m['codigo'] == municipio_codigo), None)
        return municipio['nombre'] if municipio else 'Desconocido'
    
    def _generar_info_reporte(self, tipo_reporte, municipio_codigo, fecha_inicio, fecha_fin):
        """Genera información general del reporte"""
        estilos = getSampleStyleSheet()
        elementos = []
        
        # Tabla de información
        datos_info = [
            ['Tipo de Reporte:', tipo_reporte.title()],
            ['Municipio(s):', self._obtener_nombre_municipio(municipio_codigo)],
            ['Fecha Inicio:', fecha_inicio if fecha_inicio else 'No especificada'],
            ['Fecha Fin:', fecha_fin if fecha_fin else 'No especificada'],
            ['Período:', self._calcular_periodo(fecha_inicio, fecha_fin)]
        ]
        
        tabla_info = Table(datos_info, colWidths=[2*inch, 3*inch])
        tabla_info.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elementos.append(tabla_info)
        elementos.append(Spacer(1, 20))
        
        return elementos
    
    def _calcular_periodo(self, fecha_inicio, fecha_fin):
        """Calcula el período del reporte"""
        if not fecha_inicio or not fecha_fin:
            return 'No especificado'
        
        try:
            inicio = datetime.strptime(fecha_inicio, '%Y-%m-%d')
            fin = datetime.strptime(fecha_fin, '%Y-%m-%d')
            dias = (fin - inicio).days + 1
            return f"{dias} días"
        except:
            return 'Formato de fecha inválido'
    
    def _generar_contenido_mensual(self, municipio_codigo, fecha_inicio, fecha_fin):
        """Genera contenido para reporte mensual"""
        elementos = []
        estilos = getSampleStyleSheet()
        
        # Título de sección
        elementos.append(Paragraph("Resumen Climático Mensual", estilos['Heading2']))
        elementos.append(Spacer(1, 12))
        
        # Obtener datos climáticos
        if municipio_codigo == 'todos':
            municipios = self.db_manager.obtener_municipios()
            for municipio in municipios:
                datos = self._obtener_datos_para_reporte(municipio['codigo'], fecha_inicio, fecha_fin)
                elementos.extend(self._generar_seccion_municipio(municipio['nombre'], datos))
        else:
            datos = self._obtener_datos_para_reporte(municipio_codigo, fecha_inicio, fecha_fin)
            municipio_nombre = self._obtener_nombre_municipio(municipio_codigo)
            elementos.extend(self._generar_seccion_municipio(municipio_nombre, datos))
        
        return elementos
    
    def _generar_contenido_trimestral(self, municipio_codigo, fecha_inicio, fecha_fin):
        """Genera contenido para reporte trimestral"""
        elementos = []
        estilos = getSampleStyleSheet()
        
        elementos.append(Paragraph("Análisis Climático Trimestral", estilos['Heading2']))
        elementos.append(Spacer(1, 12))
        
        # Análisis por trimestre
        elementos.append(Paragraph("Tendencias Observadas:", estilos['Heading3']))
        
        # Generar análisis de tendencias
        if municipio_codigo == 'todos':
            municipios = self.db_manager.obtener_municipios()
            for municipio in municipios:
                tendencias = self._analizar_tendencias_trimestre(municipio['codigo'], fecha_inicio, fecha_fin)
                elementos.extend(self._generar_seccion_tendencias(municipio['nombre'], tendencias))
        else:
            tendencias = self._analizar_tendencias_trimestre(municipio_codigo, fecha_inicio, fecha_fin)
            municipio_nombre = self._obtener_nombre_municipio(municipio_codigo)
            elementos.extend(self._generar_seccion_tendencias(municipio_nombre, tendencias))
        
        return elementos
    
    def _generar_contenido_anual(self, municipio_codigo, fecha_inicio, fecha_fin):
        """Genera contenido para reporte anual"""
        elementos = []
        estilos = getSampleStyleSheet()
        
        elementos.append(Paragraph("Reporte Climático Anual", estilos['Heading2']))
        elementos.append(Spacer(1, 12))
        
        # Resumen ejecutivo
        elementos.append(Paragraph("Resumen Ejecutivo", estilos['Heading3']))
        resumen = self._generar_resumen_ejecutivo(municipio_codigo, fecha_inicio, fecha_fin)
        elementos.append(Paragraph(resumen, estilos['Normal']))
        elementos.append(Spacer(1, 12))
        
        # Análisis por estaciones
        elementos.append(Paragraph("Análisis por Estaciones", estilos['Heading3']))
        analisis_estacional = self._generar_analisis_estacional(municipio_codigo, fecha_inicio, fecha_fin)
        elementos.extend(analisis_estacional)
        
        return elementos
    
    def _generar_contenido_personalizado(self, municipio_codigo, fecha_inicio, fecha_fin):
        """Genera contenido para reporte personalizado"""
        elementos = []
        estilos = getSampleStyleSheet()
        
        elementos.append(Paragraph("Reporte Personalizado", estilos['Heading2']))
        elementos.append(Spacer(1, 12))
        
        # Contenido básico similar al mensual
        if municipio_codigo == 'todos':
            municipios = self.db_manager.obtener_municipios()
            for municipio in municipios:
                datos = self._obtener_datos_para_reporte(municipio['codigo'], fecha_inicio, fecha_fin)
                elementos.extend(self._generar_seccion_municipio(municipio['nombre'], datos))
        else:
            datos = self._obtener_datos_para_reporte(municipio_codigo, fecha_inicio, fecha_fin)
            municipio_nombre = self._obtener_nombre_municipio(municipio_codigo)
            elementos.extend(self._generar_seccion_municipio(municipio_nombre, datos))
        
        return elementos
    
    def _obtener_datos_para_reporte(self, municipio_codigo, fecha_inicio, fecha_fin):
        """Obtiene y procesa datos climáticos para el reporte"""
        try:
            # Obtener datos de la base de datos
            datos_climaticos = self.db_manager.obtener_datos_climaticos(
                municipio_codigo, fecha_inicio, fecha_fin, limite=1000
            )
            
            if not datos_climaticos:
                return None
            
            # Procesar estadísticas
            temperaturas = [d['temperatura'] for d in datos_climaticos if d['temperatura']]
            humedades = [d['humedad'] for d in datos_climaticos if d['humedad']]
            precipitaciones = [d['precipitacion'] for d in datos_climaticos if d['precipitacion']]
            
            estadisticas = {
                'total_registros': len(datos_climaticos),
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
                    'promedio': round(sum(precipitaciones) / len(precipitaciones), 1) if precipitaciones else 0,
                    'dias_lluvia': len([p for p in precipitaciones if p > 0])
                }
            }
            
            return estadisticas
            
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error obteniendo datos para reporte: {str(e)}', 'ReportService')
            return None
    
    def _generar_seccion_municipio(self, municipio_nombre, datos):
        """Genera sección del reporte para un municipio específico"""
        elementos = []
        estilos = getSampleStyleSheet()
        
        if not datos:
            elementos.append(Paragraph(f"No hay datos disponibles para {municipio_nombre}", estilos['Normal']))
            elementos.append(Spacer(1, 12))
            return elementos
        
        # Título del municipio
        elementos.append(Paragraph(municipio_nombre, estilos['Heading3']))
        
        # Tabla de estadísticas
        datos_tabla = [
            ['Variable', 'Promedio', 'Máximo', 'Mínimo'],
            [
                'Temperatura (°C)',
                str(datos['temperatura']['promedio']),
                str(datos['temperatura']['maxima']),
                str(datos['temperatura']['minima'])
            ],
            [
                'Humedad (%)',
                str(datos['humedad']['promedio']),
                str(datos['humedad']['maxima']),
                str(datos['humedad']['minima'])
            ],
            [
                'Precipitación (mm)',
                str(datos['precipitacion']['promedio']),
                str(datos['precipitacion']['total']),
                '-'
            ]
        ]
        
        tabla = Table(datos_tabla, colWidths=[1.5*inch, 1*inch, 1*inch, 1*inch])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elementos.append(tabla)
        elementos.append(Spacer(1, 12))
        
        # Información adicional
        info_adicional = f"Total de registros: {datos['total_registros']} | "
        info_adicional += f"Días con lluvia: {datos['precipitacion']['dias_lluvia']}"
        elementos.append(Paragraph(info_adicional, estilos['Normal']))
        elementos.append(Spacer(1, 20))
        
        return elementos
    
    def _analizar_tendencias_trimestre(self, municipio_codigo, fecha_inicio, fecha_fin):
        """Analiza tendencias climáticas para el trimestre"""
        # Análisis simplificado
        datos = self._obtener_datos_para_reporte(municipio_codigo, fecha_inicio, fecha_fin)
        
        if not datos:
            return None
        
        # Generar observaciones básicas
        tendencias = {
            'temperatura_tendencia': 'estable',
            'precipitacion_tendencia': 'variable',
            'observaciones': [
                f"Temperatura promedio: {datos['temperatura']['promedio']}°C",
                f"Precipitación total: {datos['precipitacion']['total']}mm",
                f"Días con lluvia: {datos['precipitacion']['dias_lluvia']}"
            ]
        }
        
        return tendencias
    
    def _generar_seccion_tendencias(self, municipio_nombre, tendencias):
        """Genera sección de tendencias para un municipio"""
        elementos = []
        estilos = getSampleStyleSheet()
        
        if not tendencias:
            return elementos
        
        elementos.append(Paragraph(f"Tendencias - {municipio_nombre}", estilos['Heading4']))
        
        for observacion in tendencias['observaciones']:
            elementos.append(Paragraph(f"• {observacion}", estilos['Normal']))
        
        elementos.append(Spacer(1, 12))
        
        return elementos
    
    def _generar_resumen_ejecutivo(self, municipio_codigo, fecha_inicio, fecha_fin):
        """Genera resumen ejecutivo para reporte anual"""
        resumen = "Durante el período analizado, la región del Alto Magdalena ha mostrado "
        resumen += "variaciones climáticas características de la zona tropical. "
        resumen += "Se observaron patrones consistentes con las expectativas estacionales, "
        resumen += "incluyendo períodos de mayor precipitación y temperaturas estables. "
        resumen += "Los datos recopilados contribuyen al entendimiento del comportamiento "
        resumen += "climático local y son fundamentales para la planificación territorial."
        
        return resumen
    
    def _generar_analisis_estacional(self, municipio_codigo, fecha_inicio, fecha_fin):
        """Genera análisis por estaciones"""
        elementos = []
        estilos = getSampleStyleSheet()
        
        estaciones = [
            "Época Seca (Diciembre - Marzo)",
            "Transición (Abril - Mayo)",
            "Época Húmeda (Junio - Noviembre)"
        ]
        
        for estacion in estaciones:
            elementos.append(Paragraph(estacion, estilos['Heading4']))
            elementos.append(Paragraph("Análisis de características climáticas específicas de esta época.", estilos['Normal']))
            elementos.append(Spacer(1, 8))
        
        return elementos
    
    def obtener_reportes_disponibles(self):
        """Obtiene lista de reportes generados"""
        try:
            reportes = self.db_manager.obtener_reportes_generados()
            return reportes
        except Exception as e:
            self.db_manager.registrar_log('ERROR', f'Error obteniendo reportes: {str(e)}', 'ReportService')
            return []
    
    def generar_grafico_temperatura(self, municipio_codigo, dias=30):
        """Genera gráfico de tendencias de temperatura"""
        try:
            # Esta función requiere matplotlib - importar solo cuando se necesite
            try:
                import matplotlib.pyplot as plt
                import numpy as np
            except ImportError:
                print("matplotlib no está disponible para generar gráficos")
                return None
            
            # Implementar generación de gráfico aquí cuando se necesite
            return "grafico_placeholder.png"
        except Exception as e:
            print(f"Error generando gráfico: {e}")
            return None
