@echo off
REM Script para recrear el entorno virtual
REM Ejecutar desde el directorio raíz del proyecto

echo ========================================
echo Recreando entorno virtual...
echo ========================================
echo.

REM Eliminar venv viejo si existe
if exist "venv" (
    echo [1/4] Eliminando entorno virtual antiguo...
    rmdir /s /q venv
    echo       Eliminado correctamente.
) else (
    echo [1/4] No se encontro entorno virtual previo.
)
echo.

REM Crear nuevo venv
echo [2/4] Creando nuevo entorno virtual...
python -m venv venv
if errorlevel 1 (
    echo ERROR: No se pudo crear el entorno virtual.
    echo Verifica que Python este instalado correctamente.
    pause
    exit /b 1
)
echo       Entorno virtual creado.
echo.

REM Activar venv
echo [3/4] Activando entorno virtual...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: No se pudo activar el entorno virtual.
    pause
    exit /b 1
)
echo       Entorno virtual activado.
echo.

REM Instalar dependencias
echo [4/4] Instalando dependencias desde requirements.txt...
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: No se pudieron instalar las dependencias.
    pause
    exit /b 1
)
echo       Dependencias instaladas correctamente.
echo.

echo ========================================
echo Entorno virtual recreado exitosamente!
echo ========================================
echo.
echo Para activar el entorno virtual:
echo    venv\Scripts\activate
echo.
echo Para ejecutar la aplicacion:
echo    python app.py
echo.
pause
