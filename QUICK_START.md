# 🚀 Quick Start - ChatPDF 100% Gratuito

## ⚡ Instalación en 3 Pasos

### 1️⃣ Instalar Dependencias Python

```bash
pip install -r requirements.txt
```

### 2️⃣ Instalar y Configurar Ollama

**Windows:**
```bash
# Descarga desde: https://ollama.com/download
# Ejecuta el instalador, luego:
ollama serve
ollama pull llama3.1:8b
```

**Linux/macOS:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve
ollama pull llama3.1:8b
```

### 3️⃣ Probar el Sistema

```bash
# 1. Coloca un PDF en data/uploads/sample_paper.pdf

# 2. Extraer texto (OCR)
python test_parser.py

# 3. Indexar documento
python test_phase2.py

# 4. Chat con el documento
python test_phase3.py
```

---

## 💰 Ahorro

| Componente | ANTES | AHORA |
|------------|-------|-------|
| **OCR** | LlamaParse (pago) | PaddleOCR (gratis) |
| **LLM** | Google Gemini (pago) | Ollama (gratis) |
| **Embeddings** | Gemini (pago) | Sentence-Transformers (gratis) |
| **Costo/mes** | $100-350 | **$0** |

---

## 🔧 Configuración Rápida

### Cambiar Modelo LLM

Edita `.env`:
```bash
OLLAMA_MODEL=deepseek-r1:8b  # O llama3.1:8b, qwen2.5:7b
```

### Optimizar para GPU

Edita `app/services/ingestion/parser_academic.py` línea 54:
```python
use_gpu=True  # Cambia de False a True
```

---

## 📚 Documentación

- **Guía Completa**: `MIGRATION_GUIDE.md`
- **Changelog**: `CHANGELOG.md`
- **Script Auto**: `setup_local.py` o `setup_windows.bat`

---

## ❓ Problemas Comunes

### "Ollama no está disponible"
```bash
ollama serve  # Inicia el servidor
```

### "Modelo no encontrado"
```bash
ollama pull llama3.1:8b  # Descarga el modelo
```

### Primera ejecución muy lenta
Es normal. Los modelos se descargan una vez (~5GB total).

---

## 🎯 Resultado

✅ Sistema 100% gratuito y local
✅ Sin API keys necesarias
✅ Privacidad total (documentos no salen del servidor)
✅ Sin límites de uso
✅ Ahorro de $1,200-4,200 USD/año

**¡Disfruta tu ChatPDF sin costos!** 🎉
