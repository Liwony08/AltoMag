import sqlite3
import os
from datetime import datetime
import json

class DatabaseManager:
    """
    Gestor de base de datos para el sistema de monitoreo climático
    """
    
    def __init__(self, db_path="clima_alto_magdalena.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Inicializa la base de datos y crea las tablas necesarias"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Crear tabla de municipios
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS municipios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE NOT NULL,
                nombre TEXT NOT NULL,
                latitud REAL NOT NULL,
                longitud REAL NOT NULL,
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Crear tabla de datos climáticos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS datos_climaticos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                municipio_codigo TEXT NOT NULL,
                fecha_registro TIMESTAMP NOT NULL,
                temperatura REAL,
                humedad REAL,
                precipitacion REAL,
                viento_velocidad REAL,
                viento_direccion TEXT,
                presion_atmosferica REAL,
                indice_uv REAL,
                visibilidad REAL,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (municipio_codigo) REFERENCES municipios(codigo)
            )
        ''')
        
        # Crear tabla de datos de vegetación
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS datos_vegetacion (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                municipio_codigo TEXT NOT NULL,
                fecha_analisis DATE NOT NULL,
                area_total REAL,
                area_deforestada REAL,
                area_reforestada REAL,
                indice_vegetacion REAL,
                cambio_porcentual REAL,
                coordenadas_cambios TEXT,
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (municipio_codigo) REFERENCES municipios(codigo)
            )
        ''')
        
        # Crear tabla de alertas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alertas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                municipio_codigo TEXT,
                tipo_evento TEXT NOT NULL,
                umbral_valor REAL,
                email_destino TEXT NOT NULL,
                activa BOOLEAN DEFAULT 1,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ultima_notificacion TIMESTAMP,
                FOREIGN KEY (municipio_codigo) REFERENCES municipios(codigo)
            )
        ''')
        
        # Crear tabla de reportes generados
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reportes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo_reporte TEXT NOT NULL,
                municipio_codigo TEXT,
                fecha_inicio DATE,
                fecha_fin DATE,
                archivo_path TEXT,
                estado TEXT DEFAULT 'generado',
                fecha_generacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Crear tabla de configuración del sistema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS configuracion (
                clave TEXT PRIMARY KEY,
                valor TEXT,
                descripcion TEXT,
                fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Crear tabla de logs del sistema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs_sistema (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nivel TEXT NOT NULL,
                mensaje TEXT NOT NULL,
                modulo TEXT,
                datos_adicionales TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Insertar municipios si no existen
        self.insertar_municipios_iniciales()
    
    def insertar_municipios_iniciales(self):
        """Inserta los municipios del Alto Magdalena si no existen"""
        municipios = [
            ("25307", "Girardot", 4.3017, -74.8067),
            ("25258", "Flandes", 4.2897, -74.8133),
            ("25594", "Ricaurte", 4.2947, -74.7647),
            ("25001", "Agua de Dios", 4.3747, -74.6597),
            ("25486", "Nilo", 4.3247, -74.6197),
            ("25473", "Nariño", 4.4547, -74.6997)
        ]
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for codigo, nombre, lat, lng in municipios:
            cursor.execute('''
                INSERT OR IGNORE INTO municipios (codigo, nombre, latitud, longitud)
                VALUES (?, ?, ?, ?)
            ''', (codigo, nombre, lat, lng))
        
        conn.commit()
        conn.close()
    
    # Métodos para datos climáticos
    def insertar_dato_climatico(self, municipio_codigo, fecha, temperatura, humedad, 
                               precipitacion, viento_vel, viento_dir, presion, uv, visibilidad):
        """Inserta un nuevo registro de datos climáticos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO datos_climaticos 
            (municipio_codigo, fecha_registro, temperatura, humedad, precipitacion,
             viento_velocidad, viento_direccion, presion_atmosferica, indice_uv, visibilidad)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (municipio_codigo, fecha, temperatura, humedad, precipitacion, 
              viento_vel, viento_dir, presion, uv, visibilidad))
        
        dato_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return dato_id
    
    def obtener_datos_climaticos(self, municipio_codigo, fecha_inicio=None, fecha_fin=None, limite=100):
        """Obtiene datos climáticos filtrados"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT dc.*, m.nombre as municipio_nombre
            FROM datos_climaticos dc
            JOIN municipios m ON dc.municipio_codigo = m.codigo
            WHERE dc.municipio_codigo = ?
        '''
        params = [municipio_codigo]
        
        if fecha_inicio:
            query += ' AND dc.fecha_registro >= ?'
            params.append(fecha_inicio)
        
        if fecha_fin:
            query += ' AND dc.fecha_registro <= ?'
            params.append(fecha_fin)
        
        query += ' ORDER BY dc.fecha_registro DESC LIMIT ?'
        params.append(limite)
        
        cursor.execute(query, params)
        
        columnas = [description[0] for description in cursor.description]
        resultados = cursor.fetchall()
        
        conn.close()
        
        return [dict(zip(columnas, fila)) for fila in resultados]
    
    # Métodos para datos de vegetación
    def insertar_dato_vegetacion(self, municipio_codigo, fecha, area_total, area_deforestada, 
                                area_reforestada, indice_veg, cambio_porc, coordenadas):
        """Inserta datos de análisis de vegetación"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO datos_vegetacion 
            (municipio_codigo, fecha_analisis, area_total, area_deforestada, 
             area_reforestada, indice_vegetacion, cambio_porcentual, coordenadas_cambios)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (municipio_codigo, fecha, area_total, area_deforestada, 
              area_reforestada, indice_veg, cambio_porc, json.dumps(coordenadas)))
        
        dato_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return dato_id
    
    def obtener_cambios_vegetacion(self, municipio_codigo=None, fecha_inicio=None, fecha_fin=None):
        """Obtiene datos de cambios en vegetación"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT dv.*, m.nombre as municipio_nombre
            FROM datos_vegetacion dv
            JOIN municipios m ON dv.municipio_codigo = m.codigo
            WHERE 1=1
        '''
        params = []
        
        if municipio_codigo:
            query += ' AND dv.municipio_codigo = ?'
            params.append(municipio_codigo)
        
        if fecha_inicio:
            query += ' AND dv.fecha_analisis >= ?'
            params.append(fecha_inicio)
        
        if fecha_fin:
            query += ' AND dv.fecha_analisis <= ?'
            params.append(fecha_fin)
        
        query += ' ORDER BY dv.fecha_analisis DESC'
        
        cursor.execute(query, params)
        
        columnas = [description[0] for description in cursor.description]
        resultados = cursor.fetchall()
        
        conn.close()
        
        # Convertir coordenadas JSON de vuelta a objetos
        datos = []
        for fila in resultados:
            dato = dict(zip(columnas, fila))
            if dato['coordenadas_cambios']:
                dato['coordenadas_cambios'] = json.loads(dato['coordenadas_cambios'])
            datos.append(dato)
        
        return datos
    
    # Métodos para alertas
    def crear_alerta(self, municipio_codigo, tipo_evento, umbral_valor, email_destino):
        """Crea una nueva alerta"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO alertas (municipio_codigo, tipo_evento, umbral_valor, email_destino)
            VALUES (?, ?, ?, ?)
        ''', (municipio_codigo, tipo_evento, umbral_valor, email_destino))
        
        alerta_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return alerta_id
    
    def obtener_alertas_activas(self):
        """Obtiene todas las alertas activas"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT a.*, m.nombre as municipio_nombre
            FROM alertas a
            LEFT JOIN municipios m ON a.municipio_codigo = m.codigo
            WHERE a.activa = 1
            ORDER BY a.fecha_creacion DESC
        ''')
        
        columnas = [description[0] for description in cursor.description]
        resultados = cursor.fetchall()
        
        conn.close()
        
        return [dict(zip(columnas, fila)) for fila in resultados]
    
    # Métodos para reportes
    def registrar_reporte(self, tipo_reporte, municipio_codigo, fecha_inicio, fecha_fin, archivo_path):
        """Registra un reporte generado"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO reportes (tipo_reporte, municipio_codigo, fecha_inicio, fecha_fin, archivo_path)
            VALUES (?, ?, ?, ?, ?)
        ''', (tipo_reporte, municipio_codigo, fecha_inicio, fecha_fin, archivo_path))
        
        reporte_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return reporte_id
    
    def obtener_reportes_generados(self, limite=50):
        """Obtiene lista de reportes generados"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT r.*, m.nombre as municipio_nombre
            FROM reportes r
            LEFT JOIN municipios m ON r.municipio_codigo = m.codigo
            ORDER BY r.fecha_generacion DESC
            LIMIT ?
        ''', (limite,))
        
        columnas = [description[0] for description in cursor.description]
        resultados = cursor.fetchall()
        
        conn.close()
        
        return [dict(zip(columnas, fila)) for fila in resultados]
    
    # Métodos para configuración
    def obtener_configuracion(self, clave):
        """Obtiene un valor de configuración"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT valor FROM configuracion WHERE clave = ?', (clave,))
        resultado = cursor.fetchone()
        
        conn.close()
        
        return resultado[0] if resultado else None
    
    def establecer_configuracion(self, clave, valor, descripcion=None):
        """Establece un valor de configuración"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO configuracion (clave, valor, descripcion, fecha_modificacion)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (clave, valor, descripcion))
        
        conn.commit()
        conn.close()
    
    # Métodos para logs
    def registrar_log(self, nivel, mensaje, modulo=None, datos_adicionales=None):
        """Registra un evento en el log del sistema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        datos_json = json.dumps(datos_adicionales) if datos_adicionales else None
        
        cursor.execute('''
            INSERT INTO logs_sistema (nivel, mensaje, modulo, datos_adicionales)
            VALUES (?, ?, ?, ?)
        ''', (nivel, mensaje, modulo, datos_json))
        
        conn.commit()
        conn.close()
    
    def obtener_municipios(self):
        """Obtiene lista de todos los municipios"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM municipios ORDER BY nombre')
        
        columnas = [description[0] for description in cursor.description]
        resultados = cursor.fetchall()
        
        conn.close()
        
        return [dict(zip(columnas, fila)) for fila in resultados]
    
    def obtener_datos_climaticos_recientes(self, municipio_codigo, fecha_limite):
        """Obtiene datos climáticos recientes desde una fecha límite"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
                SELECT * FROM datos_climaticos 
                WHERE municipio_codigo = ? AND fecha_registro >= ?
                ORDER BY fecha_registro DESC
            """
            
            cursor.execute(query, (municipio_codigo, fecha_limite))
            datos = cursor.fetchall()
            
            conn.close()
            return [dict(row) for row in datos]
            
        except Exception as e:
            print(f"Error obteniendo datos climáticos recientes: {e}")
            return []
    
    def obtener_alertas_activas(self, municipio_codigo=None, tipo_alerta=None):
        """Obtiene alertas activas con filtros opcionales"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = "SELECT a.*, m.nombre as municipio_nombre FROM alertas a JOIN municipios m ON a.municipio_codigo = m.codigo WHERE a.estado = 'activa'"
            params = []
            
            if municipio_codigo:
                query += " AND a.municipio_codigo = ?"
                params.append(municipio_codigo)
                
            if tipo_alerta:
                query += " AND a.tipo = ?"
                params.append(tipo_alerta)
            
            query += " ORDER BY a.fecha_deteccion DESC"
            
            cursor.execute(query, params)
            alertas = cursor.fetchall()
            
            conn.close()
            return [dict(row) for row in alertas]
            
        except Exception as e:
            print(f"Error obteniendo alertas activas: {e}")
            return []
    
    def registrar_alerta(self, tipo, municipio_codigo, severidad, descripcion, valor_detectado, umbral):
        """Registra una nueva alerta en el sistema"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = """
                INSERT INTO alertas (tipo, municipio_codigo, severidad, descripcion, 
                                   valor_detectado, umbral, fecha_deteccion, estado)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'activa')
            """
            
            cursor.execute(query, (
                tipo, municipio_codigo, severidad, descripcion,
                valor_detectado, umbral, datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            
            conn.commit()
            alerta_id = cursor.lastrowid
            conn.close()
            return alerta_id
            
        except Exception as e:
            print(f"Error registrando alerta: {e}")
            return None
    
    def resolver_alerta(self, alerta_id, comentarios=None):
        """Marca una alerta como resuelta"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = """
                UPDATE alertas 
                SET estado = 'resuelta', fecha_resolucion = ?, comentarios_resolucion = ?
                WHERE id = ?
            """
            
            cursor.execute(query, (
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                comentarios,
                alerta_id
            ))
            
            conn.commit()
            resultado = cursor.rowcount > 0
            conn.close()
            return resultado
            
        except Exception as e:
            print(f"Error resolviendo alerta: {e}")
            return False
    
    def guardar_configuracion_alerta(self, configuracion):
        """Guarda configuración personalizada de alertas"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = """
                INSERT OR REPLACE INTO configuracion 
                (clave, valor, fecha_actualizacion)
                VALUES (?, ?, ?)
            """
            
            clave = f"alerta_{configuracion['tipo_alerta']}_{configuracion['municipio_codigo']}"
            valor = json.dumps(configuracion)
            
            cursor.execute(query, (
                clave, valor, datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            
            conn.commit()
            config_id = cursor.lastrowid
            conn.close()
            return config_id
            
        except Exception as e:
            print(f"Error guardando configuración: {e}")
            return None
    
    def obtener_estadisticas_alertas(self, fecha_inicio=None, fecha_fin=None):
        """Obtiene estadísticas de alertas en un período"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = "SELECT tipo, severidad, COUNT(*) as total FROM alertas WHERE 1=1"
            params = []
            
            if fecha_inicio:
                query += " AND fecha_deteccion >= ?"
                params.append(fecha_inicio)
                
            if fecha_fin:
                query += " AND fecha_deteccion <= ?"
                params.append(fecha_fin)
            
            query += " GROUP BY tipo, severidad ORDER BY total DESC"
            
            cursor.execute(query, params)
            estadisticas = cursor.fetchall()
            
            conn.close()
            return [dict(row) for row in estadisticas]
            
        except Exception as e:
            print(f"Error obteniendo estadísticas de alertas: {e}")
            return []
    
    def registrar_reporte(self, tipo_reporte, municipio_codigo, fecha_inicio, fecha_fin, ruta_archivo):
        """Registra un reporte generado en la base de datos"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = """
                INSERT INTO reportes_generados 
                (tipo_reporte, municipio_codigo, fecha_inicio, fecha_fin, 
                 ruta_archivo, fecha_generacion, estado)
                VALUES (?, ?, ?, ?, ?, ?, 'completado')
            """
            
            cursor.execute(query, (
                tipo_reporte, municipio_codigo, fecha_inicio, fecha_fin,
                ruta_archivo, datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            
            conn.commit()
            reporte_id = cursor.lastrowid
            conn.close()
            return reporte_id
            
        except Exception as e:
            print(f"Error registrando reporte: {e}")
            return None
    
    def obtener_reportes_generados(self, limite=50):
        """Obtiene lista de reportes generados"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
                SELECT r.*, m.nombre as municipio_nombre 
                FROM reportes_generados r 
                LEFT JOIN municipios m ON r.municipio_codigo = m.codigo
                ORDER BY r.fecha_generacion DESC 
                LIMIT ?
            """
            
            cursor.execute(query, (limite,))
            reportes = cursor.fetchall()
            
            conn.close()
            return [dict(row) for row in reportes]
            
        except Exception as e:
            print(f"Error obteniendo reportes: {e}")
            return []
