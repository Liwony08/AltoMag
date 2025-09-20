@echo off
echo.
echo =====================================
echo   SISTEMA DE MONITOREO CLIMATICO
echo        ALTO MAGDALENA
echo =====================================
echo.
echo Iniciando instalacion automatica...
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no encontrado. Por favor instale Python 3.8+ primero.
    echo Descargue desde: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [INFO] Python encontrado correctamente
echo.

REM Crear entorno virtual
echo [INFO] Creando entorno virtual...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] No se pudo crear el entorno virtual
    pause
    exit /b 1
)

REM Activar entorno virtual
echo [INFO] Activando entorno virtual...
call venv\Scripts\activate.bat

REM Actualizar pip
echo [INFO] Actualizando pip...
python -m pip install --upgrade pip

REM Instalar dependencias
echo [INFO] Instalando dependencias...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Error instalando dependencias
    pause
    exit /b 1
)

echo.
echo =====================================
echo       INSTALACION COMPLETADA
echo =====================================
echo.
echo Para ejecutar el sistema:
echo 1. Abra una terminal en esta carpeta
echo 2. Ejecute: venv\Scripts\activate
echo 3. Ejecute: cd src
echo 4. Ejecute: python app.py
echo 5. Visite: http://localhost:5000
echo.
echo Usuario demo: admin@clima.gov.co
echo Contraseña: admin123
echo.
echo Presione cualquier tecla para iniciar el sistema...
pause >nul

REM Ejecutar aplicacion
echo.
echo [INFO] Iniciando Sistema de Monitoreo Climatico...
cd src
python app.py

pause
