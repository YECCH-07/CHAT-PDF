import os
import chromadb
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.core import StorageContext

class VectorDBManager:
    """
    Gestor para la persistencia de datos vectoriales usando ChromaDB.
    Actúa como la 'Memoria a Largo Plazo' del sistema.
    """
    
    def __init__(self, persist_dir="./data/chroma_db", collection_name="academic_papers"):
        # 1. Crear cliente persistente (guarda datos en disco)
        print(f"💾 Inicializando Base de Vectores en: {persist_dir}")
        self.db_client = chromadb.PersistentClient(path=persist_dir)
        
        # 2. Crear o recuperar la colección (donde se guardan los papers)
        self.collection = self.db_client.get_or_create_collection(name=collection_name)
        
        # 3. Conector de LlamaIndex para Chroma
        self.vector_store = ChromaVectorStore(chroma_collection=self.collection)
        
        # 4. Contexto de almacenamiento (necesario para indexar)
        self.storage_context = StorageContext.from_defaults(vector_store=self.vector_store)

    def get_storage_context(self):
        return self.storage_context

    def get_vector_store(self):
        return self.vector_store