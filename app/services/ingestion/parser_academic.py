import os
import nest_asyncio
from dotenv import load_dotenv
from llama_index.core import Document

# OCR local gratuito (reemplaza LlamaParse)
try:
    from paddleocr import PaddleOCR
    import fitz  # PyMuPDF
    PADDLEOCR_AVAILABLE = True
except ImportError:
    PADDLEOCR_AVAILABLE = False
    print("⚠️  PaddleOCR no instalado. Instala con: pip install paddleocr pymupdf")

# Aplicar parche para loops asíncronos (evita errores en Jupyter/Scripts)
nest_asyncio.apply()

# Cargar variables de entorno
load_dotenv()

class AcademicParser:
    """
    Motor de ingesta especializado en Papers Académicos.
    Utiliza PaddleOCR (100% GRATUITO) para reconstruir el layout de documentos complejos.

    VENTAJAS vs LlamaParse:
    - 100% gratuito y local (sin API keys, sin límites)
    - Soporte excelente para español e inglés
    - Reconoce tablas, fórmulas y texto complejo
    - Procesa imágenes escaneadas con OCR avanzado
    """

    def __init__(self, use_ocr=True, lang='es'):
        """
        Inicializa el parser local.

        Args:
            use_ocr: Si True, usa OCR en páginas con poco texto (imágenes escaneadas)
            lang: Idioma para OCR ('es' para español, 'en' para inglés, 'latin' para ambos)
        """
        if not PADDLEOCR_AVAILABLE:
            raise ImportError(
                "❌ PaddleOCR no está instalado.\n"
                "   Instala con: pip install paddleocr pymupdf\n"
                "   O usa el script de setup: python setup_local.py"
            )

        self.use_ocr = use_ocr
        self.lang = lang

        # Configurar PaddleOCR (se descarga modelo una vez, ~10MB)
        if use_ocr:
            print("🔧 Inicializando PaddleOCR (primera vez descarga modelos ~10MB)...")
            self.ocr = PaddleOCR(
                use_angle_cls=True,      # Detecta rotación de texto
                lang=lang                # Idioma principal
            )
            print("✅ PaddleOCR listo")

    async def process_pdf(self, file_path: str):
        """
        Procesa un archivo PDF y retorna el contenido estructurado.
        Extrae texto nativo primero, y usa OCR en páginas escaneadas.
        """
        print(f"🔄 Iniciando procesamiento local (PaddleOCR) de: {file_path}")

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"El archivo {file_path} no existe.")

        try:
            # Abrir PDF con PyMuPDF
            doc = fitz.open(file_path)
            documents = []

            print(f"📄 Procesando {len(doc)} páginas...")

            for page_num in range(len(doc)):
                page = doc[page_num]

                # ESTRATEGIA HÍBRIDA: Texto nativo + OCR cuando sea necesario
                # 1. Intentar extraer texto nativo (PDFs digitales)
                text = page.get_text("text")

                # 2. Si hay poco texto (<100 caracteres), probablemente es imagen escaneada
                if self.use_ocr and len(text.strip()) < 100:
                    print(f"   📸 Página {page_num+1}: Detectada como imagen, aplicando OCR...")

                    # Convertir página a imagen
                    mat = fitz.Matrix(2, 2)  # 2x zoom para mejor calidad OCR
                    pix = page.get_pixmap(matrix=mat)
                    img_bytes = pix.tobytes("png")

                    # Aplicar OCR
                    result = self.ocr.ocr(img_bytes, cls=True)

                    # Extraer texto de resultados OCR
                    if result and result[0]:
                        ocr_lines = []
                        for line in result[0]:
                            # Formato: [[bbox], (texto, confianza)]
                            if len(line) >= 2:
                                ocr_text = line[1][0] if isinstance(line[1], tuple) else line[1]
                                ocr_lines.append(ocr_text)
                        text = "\n".join(ocr_lines)
                else:
                    print(f"   📝 Página {page_num+1}: Texto nativo extraído ({len(text)} caracteres)")

                # 3. Crear documento estructurado (compatible con LlamaIndex)
                page_doc = Document(
                    text=f"## Página {page_num + 1}\n\n{text}",
                    metadata={
                        "page_number": page_num + 1,
                        "source": os.path.basename(file_path),
                        "total_pages": len(doc)
                    }
                )
                documents.append(page_doc)

            doc.close()
            print(f"✅ Procesamiento completado. Se extrajeron {len(documents)} páginas.")
            return documents

        except Exception as e:
            print(f"❌ Error al procesar el PDF: {e}")
            raise e

    def save_to_markdown(self, documents, output_path: str):
        """
        Guarda el resultado en un archivo físico para inspección manual.
        Esto es vital para validar el Entregable 2.
        """
        full_text = "\n\n".join([doc.text for doc in documents])
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(full_text)
        
        print(f"💾 Resultado guardado en: {output_path}")
