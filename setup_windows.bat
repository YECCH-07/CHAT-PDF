@echo off
REM Script de instalación rápida para Windows
REM ChatPDF - Migración a servicios 100% gratuitos

echo ============================================================
echo   CHATPDF - INSTALACION AUTOMATICA PARA WINDOWS
echo   Migracion a servicios 100%% gratuitos y locales
echo ============================================================
echo.

REM Verificar Python
echo [1/5] Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no esta instalado
    echo Por favor descarga Python desde: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo OK - Python encontrado
echo.

REM Actualizar pip
echo [2/5] Actualizando pip...
python -m pip install --upgrade pip
echo.

REM Instalar dependencias
echo [3/5] Instalando dependencias Python...
echo Esto puede tardar varios minutos...
python -m pip install -r requirements.txt
echo.

REM Crear directorios
echo [4/5] Creando estructura de carpetas...
if not exist "data\uploads" mkdir data\uploads
if not exist "data\processed" mkdir data\processed
if not exist "data\chroma_db" mkdir data\chroma_db
echo OK - Carpetas creadas
echo.

REM Instrucciones Ollama
echo [5/5] Configuracion de Ollama...
echo.
echo IMPORTANTE: Necesitas instalar Ollama manualmente
echo.
echo Pasos:
echo 1. Descarga Ollama desde: https://ollama.com/download
echo 2. Ejecuta el instalador
echo 3. Abre una nueva terminal y ejecuta:
echo    ollama serve
echo 4. En otra terminal ejecuta:
echo    ollama pull llama3.1:8b
echo.
echo Presiona cualquier tecla para continuar...
pause >nul

echo.
echo ============================================================
echo   INSTALACION COMPLETADA
echo ============================================================
echo.
echo Siguiente paso: Instala Ollama siguiendo las instrucciones
echo.
echo Luego prueba el sistema:
echo   1. python test_parser.py
echo   2. python test_phase2.py
echo   3. python test_phase3.py
echo.
echo Coloca un PDF de prueba en: data\uploads\sample_paper.pdf
echo.
echo Para mas informacion lee: MIGRATION_GUIDE.md
echo.
pause
