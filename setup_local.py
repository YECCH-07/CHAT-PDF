#!/usr/bin/env python3
"""
Script de instalación automática para ChatPDF 100% GRATUITO Y LOCAL

Este script instala todas las dependencias necesarias y configura Ollama
para que puedas usar el sistema sin API keys de pago.

ANTES:
- LlamaParse (OCR de pago)
- Google Gemini (LLM de pago)
- Google Gemini Embeddings (de pago)

DESPUÉS:
- PaddleOCR (OCR gratuito local)
- Ollama + Llama 3.1 (LLM gratuito local)
- Sentence-Transformers (embeddings gratuitos locales)

Uso:
    python setup_local.py
"""

import subprocess
import sys
import platform
import os
from pathlib import Path


def print_header(text):
    """Imprime un encabezado destacado"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70 + "\n")


def run_command(cmd, description, check=True):
    """Ejecuta un comando del sistema con descripción"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            check=check,
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(f"✅ {description} - Completado")
            return True
        else:
            print(f"⚠️  {description} - Advertencia: {result.stderr}")
            return False
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Error: {e.stderr}")
        return False


def check_python_version():
    """Verifica que Python sea 3.8+"""
    print_header("1. VERIFICANDO PYTHON")
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")

    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ ERROR: Necesitas Python 3.8 o superior")
        print("   Descarga desde: https://www.python.org/downloads/")
        sys.exit(1)

    print("✅ Versión de Python compatible")


def install_python_dependencies():
    """Instala las dependencias de Python"""
    print_header("2. INSTALANDO DEPENDENCIAS PYTHON")

    # Actualizar pip
    run_command(
        f"{sys.executable} -m pip install --upgrade pip",
        "Actualizando pip"
    )

    # Instalar requirements
    if os.path.exists("requirements.txt"):
        run_command(
            f"{sys.executable} -m pip install -r requirements.txt",
            "Instalando dependencias desde requirements.txt"
        )
    else:
        print("❌ ERROR: No se encontró requirements.txt")
        sys.exit(1)


def setup_ollama():
    """Configura Ollama y descarga el modelo"""
    print_header("3. CONFIGURANDO OLLAMA (LLM LOCAL)")

    system = platform.system()

    # Verificar si Ollama ya está instalado
    result = subprocess.run(
        "ollama --version",
        shell=True,
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        print(f"✅ Ollama ya está instalado: {result.stdout.strip()}")
    else:
        print("📦 Ollama no está instalado. Instalando...")

        if system == "Linux":
            print("   Instalando Ollama en Linux...")
            run_command(
                "curl -fsSL https://ollama.com/install.sh | sh",
                "Instalando Ollama (Linux)"
            )

        elif system == "Darwin":  # macOS
            print("   Instalando Ollama en macOS...")
            print("   Por favor descarga Ollama desde: https://ollama.com/download")
            print("   Presiona Enter cuando hayas instalado Ollama...")
            input()

        elif system == "Windows":
            print("   ⚠️  Detectado Windows")
            print("   Por favor descarga Ollama desde: https://ollama.com/download")
            print("   Presiona Enter cuando hayas instalado Ollama...")
            input()

        else:
            print(f"   ⚠️  Sistema operativo no reconocido: {system}")
            print("   Por favor descarga Ollama manualmente desde: https://ollama.com/download")
            return

    # Descargar modelo Llama 3.1
    print("\n📥 Descargando modelo Llama 3.1 (8B) - Esto puede tardar varios minutos...")
    print("   Tamaño aproximado: 4.7GB")

    # Verificar si el modelo ya existe
    check_model = subprocess.run(
        "ollama list",
        shell=True,
        capture_output=True,
        text=True
    )

    if "llama3.1:8b" in check_model.stdout:
        print("✅ Modelo llama3.1:8b ya está descargado")
    else:
        run_command(
            "ollama pull llama3.1:8b",
            "Descargando llama3.1:8b",
            check=False
        )

    print("\n💡 MODELOS ALTERNATIVOS que puedes descargar:")
    print("   - ollama pull deepseek-r1:8b    (Mejor razonamiento)")
    print("   - ollama pull qwen2.5:7b        (Excelente alternativa)")
    print("   - ollama pull llama3.1:70b      (Mejor calidad, requiere ~40GB RAM)")


def test_installation():
    """Prueba que todo esté instalado correctamente"""
    print_header("4. VERIFICANDO INSTALACIÓN")

    # Test 1: PaddleOCR
    try:
        import paddleocr
        print("✅ PaddleOCR instalado correctamente")
    except ImportError:
        print("❌ PaddleOCR no se pudo importar")

    # Test 2: PyMuPDF
    try:
        import fitz
        print("✅ PyMuPDF (fitz) instalado correctamente")
    except ImportError:
        print("❌ PyMuPDF no se pudo importar")

    # Test 3: Sentence-Transformers
    try:
        import sentence_transformers
        print("✅ Sentence-Transformers instalado correctamente")
    except ImportError:
        print("❌ Sentence-Transformers no se pudo importar")

    # Test 4: LlamaIndex
    try:
        import llama_index
        print("✅ LlamaIndex instalado correctamente")
    except ImportError:
        print("❌ LlamaIndex no se pudo importar")

    # Test 5: Ollama
    result = subprocess.run(
        "ollama --version",
        shell=True,
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        print(f"✅ Ollama instalado: {result.stdout.strip()}")
    else:
        print("❌ Ollama no está disponible")


def create_directories():
    """Crea las carpetas necesarias"""
    print_header("5. CREANDO ESTRUCTURA DE CARPETAS")

    directories = [
        "data/uploads",
        "data/processed",
        "data/chroma_db"
    ]

    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Carpeta creada: {directory}")


def print_next_steps():
    """Muestra los siguientes pasos"""
    print_header("🎉 INSTALACIÓN COMPLETADA")

    print("""
✅ Tu sistema ChatPDF ahora es 100% GRATUITO Y LOCAL

📋 SIGUIENTES PASOS:

1. Asegúrate de que Ollama esté corriendo:
   $ ollama serve

2. Prueba el sistema:
   $ python test_parser.py      # Fase 1: Extraer texto de PDFs
   $ python test_phase2.py       # Fase 2: Indexar en base vectorial
   $ python test_phase3.py       # Fase 3: Chat con el documento

3. Coloca un PDF de prueba en:
   data/uploads/sample_paper.pdf

💰 AHORRO ESTIMADO: $100-350/mes → $0

🔧 CONFIGURACIÓN:
- Archivo .env ya actualizado (no necesitas API keys)
- Modelo LLM: llama3.1:8b (puedes cambiar en .env)
- Embeddings: BAAI/bge-base-en-v1.5 (configurable en chat_service.py)
- OCR: PaddleOCR con español (configurable en parser_academic.py)

📚 DOCUMENTACIÓN:
- Ollama: https://ollama.com
- PaddleOCR: https://github.com/PaddlePaddle/PaddleOCR
- Sentence-Transformers: https://www.sbert.net

⚠️  NOTA: La primera vez que uses cada servicio:
- PaddleOCR descargará modelos (~10MB)
- Sentence-Transformers descargará modelos (~500MB)
- Todos se almacenan en caché para uso futuro

🚀 ¡Todo listo para usar!
""")


def main():
    """Función principal"""
    print("""
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║   🎯 CHATPDF - MIGRACIÓN A SERVICIOS 100% GRATUITOS Y LOCALES   ║
║                                                                    ║
║   Este script configurará tu sistema para usar:                   ║
║   ✓ PaddleOCR (reemplaza LlamaParse)                             ║
║   ✓ Ollama + Llama 3.1 (reemplaza Google Gemini)                 ║
║   ✓ Sentence-Transformers (reemplaza Google Embeddings)          ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝
""")

    input("Presiona Enter para comenzar la instalación...")

    try:
        check_python_version()
        install_python_dependencies()
        create_directories()
        setup_ollama()
        test_installation()
        print_next_steps()

    except KeyboardInterrupt:
        print("\n\n⚠️  Instalación cancelada por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error durante la instalación: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
