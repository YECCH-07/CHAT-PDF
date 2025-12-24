import asyncio
import os
import json
import sys
from app.services.ingestion.parser_academic import AcademicParser

# Fix encoding for Windows terminal
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

async def main():
    # 1. Configuración
    # Ruta del archivo PDF que quieres probar (Asegúrate de poner uno aquí)
    pdf_path = "data/uploads/sample_paper.pdf" 
    
    # Rutas de salida: El texto para la IA (.md) y los datos para las citas (.json)
    output_path = "data/processed/paper_resultado.md"
    json_output_path = "data/processed/paper_metadata.json"
    
    # Crear carpetas necesarias si no existen
    os.makedirs("data/uploads", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)

    # Verificar si el usuario puso el archivo
    if not os.path.exists(pdf_path):
        print(f"⚠️  AVISO: No encontré el archivo en '{pdf_path}'.")
        print("   Por favor, copia un PDF científico en esa carpeta y llámalo 'sample_paper.pdf' para probar.")
        return

    # 2. Instanciar el Parser (Motor de Lectura)
    try:
        print(f"🚀 Iniciando procesamiento de: {pdf_path}")
        parser = AcademicParser()
        
        # 3. Ejecutar la extracción (Llamada a LlamaParse)
        print("--- Analizando estructura del documento (Tablas, Columnas, Fórmulas) ---")
        documents = await parser.process_pdf(pdf_path)
        
        # 4. Guardar resultado TEXTUAL (Markdown)
        # Esto es lo que leerá el LLM para entender el contenido
        parser.save_to_markdown(documents, output_path)

        # 5. Guardar METADATOS (JSON) - CRÍTICO PARA TU TESIS
        # Aquí guardamos qué texto pertenece a qué página para poder citar después
        print("💾 Guardando metadatos para trazabilidad (Anti-Alucinaciones)...")
        docs_data = []
        
        for doc in documents:
            # Creamos un objeto limpio con la info necesaria
           # ... dentro del bucle for doc in documents ...
             docs_data.append({
            "text": doc.text,  # <--- ¡ESTA LÍNEA ES LA QUE FALTABA!
            "page_content_preview": doc.text[:100] + "...",
            "metadata": doc.metadata
        })
            
            
        with open(json_output_path, "w", encoding="utf-8") as f:
            json.dump(docs_data, f, ensure_ascii=False, indent=4)
            
        print(f"✅ Archivo de metadatos generado en: {json_output_path}")
        
        # 6. Previsualización en consola
        print("\n--- Previsualización del Resultado (Primeros 500 caracteres) ---")
        print(documents[0].text[:500])
        print("...\n---------------------------------------------------------------------")
        print("🎉 ¡Éxito! Fase 1 completada.")
        print("   Ahora tienes un .md (contenido) y un .json (estructura) listos para la Fase 2.")

    except Exception as e:
        print(f"❌ Error crítico en el test: {e}")

if __name__ == "__main__":
    asyncio.run(main())