/**
 * Dashboard JavaScript para Sistema de Monitoreo Climático Alto Magdalena
 * Maneja la carga de datos, actualización de widgets y interacciones del usuario
 */

class DashboardManager {
    constructor() {
        this.intervalos = {};
        this.datosCache = {};
        this.configuracion = {
            actualizacionAutomatica: true,
            intervaloPrincipal: 300000, // 5 minutos
            intervaloAlertas: 60000,    // 1 minuto
            formatoFecha: 'es-CO'
        };
        
        this.inicializar();
    }

    inicializar() {
        this.configurarEventListeners();
        this.cargarDatosIniciales();
        this.iniciarActualizacionAutomatica();
        this.verificarConexion();
    }

    configurarEventListeners() {
        document.addEventListener('DOMContentLoaded', () => {
            // Manejar tooltips de Bootstrap
            this.inicializarTooltips();
            
            // Configurar botones de acción
            this.configurarBotonesAccion();
            
            // Manejar cambios de configuración
            this.configurarAjustes();
        });

        // Manejar errores globales
        window.addEventListener('error', (event) => {
            console.error('Error JavaScript:', event.error);
            this.mostrarNotificacion('Error en la aplicación', 'error');
        });

        // Manejar cambios de conectividad
        window.addEventListener('online', () => {
            this.mostrarNotificacion('Conexión restaurada', 'success');
            this.cargarDatosIniciales();
        });

        window.addEventListener('offline', () => {
            this.mostrarNotificacion('Sin conexión a internet', 'warning');
        });
    }

    async cargarDatosIniciales() {
        try {
            this.mostrarCargando('datos-principales', true);
            
            // Cargar datos del dashboard principal
            const datosPromise = this.cargarDatosDashboard();
            const alertasPromise = this.cargarAlertasRecientes();
            const estadisticasPromise = this.cargarEstadisticasGenerales();

            const [datos, alertas, estadisticas] = await Promise.all([
                datosPromise, alertasPromise, estadisticasPromise
            ]);

            this.actualizarWidgetsPrincipales(datos);
            this.actualizarListaAlertas(alertas);
            this.actualizarEstadisticasGenerales(estadisticas);

        } catch (error) {
            console.error('Error cargando datos iniciales:', error);
            this.mostrarNotificacion('Error cargando datos del dashboard', 'error');
        } finally {
            this.mostrarCargando('datos-principales', false);
        }
    }

    async cargarDatosDashboard() {
        try {
            const response = await fetch('/api/dashboard');
            const data = await response.json();
            
            if (!data.success) {
                throw new Error(data.error || 'Error en la respuesta del servidor');
            }
            
            return data;
        } catch (error) {
            console.error('Error cargando dashboard:', error);
            return null;
        }
    }

    async cargarAlertasRecientes() {
        try {
            const response = await fetch('/api/alertas/recientes');
            const data = await response.json();
            
            if (data.success) {
                return data.alertas;
            }
            return [];
        } catch (error) {
            console.error('Error cargando alertas:', error);
            return [];
        }
    }

    async cargarEstadisticasGenerales() {
        try {
            const response = await fetch('/api/estadisticas/generales');
            const data = await response.json();
            
            if (data.success) {
                return data.estadisticas;
            }
            return null;
        } catch (error) {
            console.error('Error cargando estadísticas:', error);
            return null;
        }
    }

    actualizarWidgetsPrincipales(datos) {
        if (!datos) return;

        // Actualizar temperatura promedio
        const tempElement = document.getElementById('temp-promedio');
        if (tempElement && datos.temperatura_promedio !== undefined) {
            this.animarContador(tempElement, datos.temperatura_promedio, '°C');
        }

        // Actualizar precipitación
        const precipElement = document.getElementById('precipitacion-total');
        if (precipElement && datos.precipitacion_total !== undefined) {
            this.animarContador(precipElement, datos.precipitacion_total, ' mm');
        }

        // Actualizar alertas activas
        const alertasElement = document.getElementById('alertas-activas');
        if (alertasElement && datos.alertas_activas !== undefined) {
            this.animarContador(alertasElement, datos.alertas_activas);
            
            // Cambiar color según número de alertas
            this.actualizarColorAlertas(alertasElement.closest('.card'), datos.alertas_activas);
        }

        // Actualizar última actualización
        const ultimaActElement = document.getElementById('ultima-actualizacion');
        if (ultimaActElement) {
            ultimaActElement.textContent = new Date().toLocaleString(this.configuracion.formatoFecha);
        }

        // Guardar en cache
        this.datosCache.dashboard = datos;
    }

    actualizarListaAlertas(alertas) {
        const contenedor = document.getElementById('alertas-recientes');
        if (!contenedor) return;

        if (!alertas || alertas.length === 0) {
            contenedor.innerHTML = `
                <div class="text-center text-muted py-4">
                    <i class="fas fa-check-circle fa-3x mb-3 text-success"></i>
                    <p class="h5">No hay alertas activas</p>
                    <small>Todos los sistemas funcionan normalmente</small>
                </div>
            `;
            return;
        }

        let html = '';
        alertas.slice(0, 5).forEach((alerta, index) => {
            const severityClass = this.obtenerClaseSeveridad(alerta.severidad);
            const icono = this.obtenerIconoAlerta(alerta.tipo);
            
            html += `
                <div class="alert alert-${severityClass} alert-dismissible fade show slide-in-left" 
                     style="animation-delay: ${index * 0.1}s">
                    <div class="d-flex align-items-start">
                        <i class="${icono} fa-lg me-3 mt-1"></i>
                        <div class="flex-grow-1">
                            <h6 class="alert-heading mb-1">
                                ${alerta.municipio_nombre}
                                <span class="badge bg-${severityClass} ms-2">${alerta.severidad.toUpperCase()}</span>
                            </h6>
                            <p class="mb-1">${alerta.descripcion}</p>
                            <small class="text-muted">
                                <i class="fas fa-clock"></i> 
                                ${this.formatearFecha(alerta.fecha_deteccion)}
                            </small>
                        </div>
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                </div>
            `;
        });

        contenedor.innerHTML = html;
    }

    actualizarEstadisticasGenerales(estadisticas) {
        if (!estadisticas) return;

        // Implementar actualización de estadísticas adicionales
        console.log('Estadísticas generales:', estadisticas);
    }

    animarContador(elemento, valorFinal, sufijo = '') {
        const valorInicial = 0;
        const duracion = 1000; // 1 segundo
        const incremento = (valorFinal - valorInicial) / (duracion / 16);
        let valorActual = valorInicial;

        const animacion = () => {
            valorActual += incremento;
            if (valorActual >= valorFinal) {
                elemento.textContent = valorFinal + sufijo;
                return;
            }
            elemento.textContent = Math.round(valorActual) + sufijo;
            requestAnimationFrame(animacion);
        };

        requestAnimationFrame(animacion);
    }

    actualizarColorAlertas(cardElement, numAlertas) {
        if (!cardElement) return;

        // Remover clases anteriores
        cardElement.classList.remove('bg-success', 'bg-warning', 'bg-danger');
        
        // Aplicar clase según número de alertas
        if (numAlertas === 0) {
            cardElement.classList.add('bg-success');
        } else if (numAlertas <= 2) {
            cardElement.classList.add('bg-warning');
        } else {
            cardElement.classList.add('bg-danger');
        }
    }

    obtenerClaseSeveridad(severidad) {
        const clases = {
            'baja': 'info',
            'media': 'warning',
            'alta': 'danger'
        };
        return clases[severidad] || 'secondary';
    }

    obtenerIconoAlerta(tipo) {
        const iconos = {
            'temperatura_alta': 'fas fa-thermometer-full text-danger',
            'temperatura_baja': 'fas fa-thermometer-empty text-info',
            'lluvia_intensa': 'fas fa-cloud-rain text-primary',
            'humedad_alta': 'fas fa-tint text-info',
            'sequia': 'fas fa-sun text-warning'
        };
        return iconos[tipo] || 'fas fa-exclamation-triangle';
    }

    formatearFecha(fechaString) {
        try {
            const fecha = new Date(fechaString);
            return fecha.toLocaleString(this.configuracion.formatoFecha, {
                day: '2-digit',
                month: '2-digit',
                year: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
        } catch (error) {
            return fechaString;
        }
    }

    iniciarActualizacionAutomatica() {
        if (this.configuracion.actualizacionAutomatica) {
            // Actualización principal cada 5 minutos
            this.intervalos.principal = setInterval(() => {
                this.cargarDatosIniciales();
            }, this.configuracion.intervaloPrincipal);

            // Actualización de alertas cada minuto
            this.intervalos.alertas = setInterval(() => {
                this.cargarAlertasRecientes().then(alertas => {
                    this.actualizarListaAlertas(alertas);
                });
            }, this.configuracion.intervaloAlertas);
        }
    }

    detenerActualizacionAutomatica() {
        Object.values(this.intervalos).forEach(intervalo => {
            clearInterval(intervalo);
        });
        this.intervalos = {};
    }

    configurarBotonesAccion() {
        // Configurar botones de navegación rápida
        document.querySelectorAll('[data-action]').forEach(boton => {
            boton.addEventListener('click', (e) => {
                const accion = e.currentTarget.dataset.action;
                this.ejecutarAccion(accion, e.currentTarget);
            });
        });
    }

    ejecutarAccion(accion, elemento) {
        switch (accion) {
            case 'actualizar-datos':
                this.cargarDatosIniciales();
                break;
            case 'exportar-datos':
                this.exportarDatos();
                break;
            case 'configurar-alertas':
                this.abrirConfiguracionAlertas();
                break;
            default:
                console.log('Acción no reconocida:', accion);
        }
    }

    async exportarDatos() {
        try {
            this.mostrarNotificacion('Preparando exportación...', 'info');
            
            const response = await fetch('/api/exportar/datos', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    formato: 'excel',
                    periodo: '30d'
                })
            });

            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `datos_climaticos_${new Date().toISOString().split('T')[0]}.xlsx`;
                a.click();
                window.URL.revokeObjectURL(url);
                
                this.mostrarNotificacion('Datos exportados exitosamente', 'success');
            } else {
                throw new Error('Error en la exportación');
            }
        } catch (error) {
            console.error('Error exportando datos:', error);
            this.mostrarNotificacion('Error exportando datos', 'error');
        }
    }

    abrirConfiguracionAlertas() {
        // Implementar modal de configuración de alertas
        console.log('Abriendo configuración de alertas');
    }

    configurarAjustes() {
        // Configurar toggles de ajustes
        const toggleAutomatico = document.getElementById('actualizacion-automatica');
        if (toggleAutomatico) {
            toggleAutomatico.checked = this.configuracion.actualizacionAutomatica;
            toggleAutomatico.addEventListener('change', (e) => {
                this.configuracion.actualizacionAutomatica = e.target.checked;
                if (e.target.checked) {
                    this.iniciarActualizacionAutomatica();
                } else {
                    this.detenerActualizacionAutomatica();
                }
            });
        }
    }

    inicializarTooltips() {
        // Inicializar tooltips de Bootstrap si están disponibles
        if (typeof bootstrap !== 'undefined') {
            const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
            tooltipTriggerList.map(function (tooltipTriggerEl) {
                return new bootstrap.Tooltip(tooltipTriggerEl);
            });
        }
    }

    mostrarCargando(contenedorId, mostrar) {
        const contenedor = document.getElementById(contenedorId);
        if (!contenedor) return;

        if (mostrar) {
            const overlay = document.createElement('div');
            overlay.className = 'loading-overlay position-absolute w-100 h-100 d-flex justify-content-center align-items-center';
            overlay.style.cssText = 'top: 0; left: 0; background: rgba(255,255,255,0.8); z-index: 999;';
            overlay.innerHTML = `
                <div class="text-center">
                    <div class="spinner-border text-primary mb-2" role="status"></div>
                    <div class="small text-muted">Cargando datos...</div>
                </div>
            `;
            
            // Hacer el contenedor relativo si no lo es
            if (getComputedStyle(contenedor).position === 'static') {
                contenedor.style.position = 'relative';
            }
            
            contenedor.appendChild(overlay);
        } else {
            const overlay = contenedor.querySelector('.loading-overlay');
            if (overlay) {
                overlay.remove();
            }
        }
    }

    mostrarNotificacion(mensaje, tipo = 'info', duracion = 5000) {
        // Crear contenedor de notificaciones si no existe
        let contenedor = document.getElementById('notificaciones-container');
        if (!contenedor) {
            contenedor = document.createElement('div');
            contenedor.id = 'notificaciones-container';
            contenedor.className = 'position-fixed top-0 end-0 p-3';
            contenedor.style.zIndex = '9999';
            document.body.appendChild(contenedor);
        }

        // Crear notificación
        const notificacion = document.createElement('div');
        notificacion.className = `toast align-items-center text-white bg-${tipo} border-0`;
        notificacion.setAttribute('role', 'alert');
        notificacion.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">
                    <i class="fas fa-${this.obtenerIconoTipo(tipo)} me-2"></i>
                    ${mensaje}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;

        contenedor.appendChild(notificacion);

        // Mostrar toast si Bootstrap está disponible
        if (typeof bootstrap !== 'undefined') {
            const toast = new bootstrap.Toast(notificacion, { delay: duracion });
            toast.show();
            
            // Eliminar elemento después de que se oculte
            notificacion.addEventListener('hidden.bs.toast', () => {
                notificacion.remove();
            });
        } else {
            // Fallback sin Bootstrap
            setTimeout(() => {
                notificacion.remove();
            }, duracion);
        }
    }

    obtenerIconoTipo(tipo) {
        const iconos = {
            'success': 'check-circle',
            'error': 'exclamation-circle',
            'warning': 'exclamation-triangle',
            'info': 'info-circle'
        };
        return iconos[tipo] || 'info-circle';
    }

    async verificarConexion() {
        try {
            const response = await fetch('/api/status', { 
                method: 'HEAD',
                cache: 'no-cache'
            });
            
            if (response.ok) {
                console.log('Conexión al servidor establecida');
                return true;
            } else {
                this.mostrarNotificacion('Problemas de conexión con el servidor', 'warning');
                return false;
            }
        } catch (error) {
            this.mostrarNotificacion('Sin conexión al servidor', 'error');
            return false;
        }
    }

    // Método para limpiar recursos al cerrar la página
    limpiar() {
        this.detenerActualizacionAutomatica();
        Object.keys(this.datosCache).forEach(key => {
            delete this.datosCache[key];
        });
    }
}

// Inicializar el dashboard cuando se cargue la página
let dashboardManager;

document.addEventListener('DOMContentLoaded', function() {
    dashboardManager = new DashboardManager();
});

// Limpiar recursos al cerrar la página
window.addEventListener('beforeunload', function() {
    if (dashboardManager) {
        dashboardManager.limpiar();
    }
});

// Exportar funciones globales para uso en plantillas
window.DashboardManager = DashboardManager;
window.dashboardManager = dashboardManager;
