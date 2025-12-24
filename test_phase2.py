import json
import os
import asyncio
import warnings
import sys
from dotenv import load_dotenv, find_dotenv

# Fix encoding for Windows terminal
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Componentes de LlamaIndex
from llama_index.core import Document, VectorStoreIndex, Settings

# Embeddings locales gratuitos (reemplaza Google Gemini)
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

# Importamos nuestro gestor de DB
from app.services.storage.vector_db import VectorDBManager

# Cargar variables de entorno
load_dotenv(find_dotenv())

# Filtrar advertencias de depreciación para limpiar la salida
warnings.filterwarnings("ignore", category=DeprecationWarning)

# --- CONFIGURACIÓN GLOBAL DE IA (100% GRATUITO Y LOCAL) ---
print("🔢 Configurando embeddings locales (Sentence-Transformers)...")
print("   (Primera vez descarga modelo ~500MB, luego usa caché)")

try:
    # Usar HuggingFace embeddings locales (GRATIS)
    Settings.embed_model = HuggingFaceEmbedding(
        model_name="BAAI/bge-base-en-v1.5",  # Mejor balance rendimiento/tamaño
        trust_remote_code=True
    )
    print("✅ Embeddings configurados: BAAI/bge-base-en-v1.5")

    # Forzamos LLM a None porque en esta fase solo indexamos
    Settings.llm = None

except Exception as e:
    print(f"❌ Error al configurar embeddings: {e}")
    print("   -> Intentando modelo alternativo más ligero...")

    # Fallback a modelo más ligero
    Settings.embed_model = HuggingFaceEmbedding(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    print("✅ Embeddings configurados (fallback): all-MiniLM-L6-v2")

async def main():
    json_path = "data/processed/paper_metadata.json"
    
    print("--- INICIANDO FASE 2: INDEXACIÓN Y MEMORIA ---")
    
    # 1. Cargar los datos procesados en Fase 1
    if not os.path.exists(json_path):
        print(f"❌ Error: No encuentro {json_path}. Ejecuta primero la Fase 1.")
        return

    print("📖 Cargando metadatos de Fase 1...")
    with open(json_path, "r", encoding="utf-8") as f:
        data_fase_1 = json.load(f)

    # 2. Reconstruir Documentos (Objetos LlamaIndex)
    documents = []
    for i, item in enumerate(data_fase_1):
        # Validación Robusta: Buscamos 'text' o 'page_content_preview'
        text_content = item.get("text")
        
        if not text_content:
            print(f"⚠️ Alerta en nodo {i}: No se encontró campo 'text' completo. Usando preview o placeholder.")
            print("   -> SUGERENCIA: Vuelve a ejecutar la Fase 1 asegurándote de guardar 'doc.text'.")
            # Intentamos usar el preview para no romper el proceso, o un texto vacío
            text_content = item.get("page_content_preview", "")
            if not text_content:
                continue # Saltamos si no hay nada de texto
        
        doc = Document(
            text=text_content,
            metadata=item.get("metadata", {}) 
        )
        documents.append(doc)
    
    if not documents:
        print("❌ No se pudieron construir documentos válidos. Revisa tu JSON.")
        return

    print(f"🔄 Preparando {len(documents)} nodos documentales para vectorización...")

    # 3. Inicializar Base de Datos Vectorial (ChromaDB)
    try:
        db_manager = VectorDBManager()
    except Exception as e:
        print(f"❌ Error al conectar con ChromaDB: {e}")
        return
    
    # 4. Crear el Índice (La Magia)
    print("🧠 Generando embeddings con GEMINI y guardando en disco...")
    print("   (Si esto falla, verifica tu cuota en Google AI Studio)")
    
    try:
        # Pasamos explícitamente el embed_model al índice por seguridad
        index = VectorStoreIndex.from_documents(
            documents, 
            storage_context=db_manager.get_storage_context(),
            embed_model=Settings.embed_model, 
            show_progress=True
        )
        print("✅ Indexación completada y guardada en 'data/chroma_db'.")
    except Exception as e:
        print(f"❌ Error durante la indexación: {e}")
        if "OpenAI" in str(e):
             print("   -> PISTA: LlamaIndex intentó usar OpenAI. Verifica que Settings.embed_model esté bien asignado.")
        return

    # 5. Prueba de Recuperación (Retrieval Test)
    print("\n--- PRUEBA DE RECUPERACIÓN (ANTI-ALUCINACIONES) ---")
    try:
        query_engine = index.as_query_engine(similarity_top_k=1)
        response = query_engine.query("¿De qué trata este documento?")
        
        if response.source_nodes:
            print(f"🔎 Pregunta: ¿De qué trata este documento?")
            print(f"📄 Fuente recuperada (Metadatos): {response.source_nodes[0].metadata}")
            print(f"📝 Texto recuperado: {response.source_nodes[0].get_text()[:200]}...")
        else:
            print("⚠️ No se recuperó información. Verifica tus embeddings.")
    except Exception as e:
        print(f"⚠️ Error al consultar (posiblemente falta configurar LLM para respuesta, pero la indexación funcionó): {e}")
        print("   Nota: Para esta prueba solo nos importa que la 'Indexación' (Paso 4) haya funcionado.")

if __name__ == "__main__":
    asyncio.run(main())