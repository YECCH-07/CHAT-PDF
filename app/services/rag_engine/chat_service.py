import os
from dotenv import load_dotenv
from llama_index.core import VectorStoreIndex, Settings, PromptTemplate

# LLM local gratuito (reemplaza Google Gemini)
try:
    from llama_index.llms.ollama import Ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("⚠️  Ollama integration no instalado. Instala con: pip install llama-index-llms-ollama")

# Embeddings locales gratuitos (reemplaza Google Gemini Embeddings)
try:
    from llama_index.embeddings.huggingface import HuggingFaceEmbedding
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    EMBEDDINGS_AVAILABLE = False
    print("⚠️  HuggingFace embeddings no instalado. Instala con: pip install llama-index-embeddings-huggingface sentence-transformers")

# Reutilizamos tu gestor de DB de la Fase 2
from app.services.storage.vector_db import VectorDBManager

# Nuevos sistemas anti-alucinación
from app.services.rag_engine.reranker import SemanticReranker
from app.services.rag_engine.citation import CitationManager

load_dotenv()

class AcademicChatService:
    """
    Servicio de chat académico 100% GRATUITO y LOCAL.

    VENTAJAS vs Google Gemini:
    - 100% gratuito (sin API keys, sin límites de tokens)
    - Privacidad total (tus documentos nunca salen de tu servidor)
    - Sin latencia de red (más rápido)
    - Sin dependencias externas (no más "API rate limit exceeded")
    - Customizable (puedes cambiar modelos según necesites)
    """

    def __init__(self, ollama_model=None, ollama_base_url=None):
        """
        Inicializa el servicio de chat con modelos locales.

        Args:
            ollama_model: Modelo Ollama a usar (opciones: "llama3.1:8b", "deepseek-r1:8b", "qwen2.5:7b")
                         Si no se especifica, lee de la variable OLLAMA_MODEL en .env
            ollama_base_url: URL del servidor Ollama (default: localhost:11434)
                            Si no se especifica, lee de la variable OLLAMA_BASE_URL en .env
        """
        # Leer configuración desde variables de entorno si no se proporcionan
        if ollama_model is None:
            ollama_model = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
        if ollama_base_url is None:
            ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        # 1. Configurar el "Cerebro" (LLM Local)
        if not OLLAMA_AVAILABLE:
            raise ImportError(
                "❌ Ollama integration no está instalado.\n"
                "   Instala con: pip install llama-index-llms-ollama\n"
                "   También necesitas Ollama corriendo: https://ollama.com"
            )

        print(f"🧠 Configurando LLM local: {ollama_model}")
        try:
            self.llm = Ollama(
                model=ollama_model,
                base_url=ollama_base_url,
                temperature=0.1,           # Respuestas determinísticas (reduce alucinaciones)
                request_timeout=120.0,     # Timeout generoso
                context_window=4096        # Ventana de contexto
            )

            # Test de conexión
            test_response = self.llm.complete("test")
            print(f"✅ Ollama conectado correctamente ({ollama_model})")

        except Exception as e:
            raise ConnectionError(
                f"❌ No se puede conectar con Ollama en {ollama_base_url}\n"
                f"   Error: {e}\n\n"
                f"   SOLUCIÓN:\n"
                f"   1. Instala Ollama: curl -fsSL https://ollama.com/install.sh | sh\n"
                f"   2. Descarga modelo: ollama pull {ollama_model}\n"
                f"   3. Inicia servidor: ollama serve\n"
            )

        Settings.llm = self.llm

        # 2. Configurar embeddings locales (Sentence-Transformers)
        if not EMBEDDINGS_AVAILABLE:
            raise ImportError(
                "❌ HuggingFace embeddings no está instalado.\n"
                "   Instala con: pip install llama-index-embeddings-huggingface sentence-transformers torch\n"
            )

        print("🔢 Configurando embeddings locales (Sentence-Transformers)...")
        # Usar modelo lightweight pero preciso
        embed_model = HuggingFaceEmbedding(
            model_name="BAAI/bge-base-en-v1.5",  # Mejor balance rendimiento/tamaño
            trust_remote_code=True
        )
        Settings.embed_model = embed_model
        print("✅ Embeddings configurados")
        
        # 2. Conectar a la "Memoria" (ChromaDB)
        print("🧠 Cargando memoria a largo plazo (Vectores)...")
        db_manager = VectorDBManager()
        self.index = VectorStoreIndex.from_vector_store(
            vector_store=db_manager.get_vector_store()
        )

        # 3. Inicializar sistemas anti-alucinación
        print("🛡️  Configurando sistemas anti-alucinación...")
        try:
            self.reranker = SemanticReranker(device="cpu")
            print("✅ Reranker cargado")
        except Exception as e:
            print(f"⚠️  Reranker no disponible: {e}")
            self.reranker = None

        self.citation_manager = CitationManager(
            citation_style="academic",
            show_confidence=True
        )
        print("✅ Gestor de citaciones configurado")

    def get_chat_engine(self):
        """
        Configura el motor de chat con las reglas 'Anti-Alucinaciones'.
        """
        
        # 3. Prompt Engineering Anti-Alucinaciones
        system_prompt = (
            "Eres un Asistente de Investigación Académica riguroso y preciso.\n"
            "Tu objetivo es responder preguntas basándote ÚNICAMENTE en el contexto proporcionado del paper.\n"
            "---------------------\n"
            "REGLAS OBLIGATORIAS:\n"
            "1. Usa SOLO la información del contexto recuperado para responder.\n"
            "2. Si la respuesta NO está en el contexto, di explícitamente: 'La información no se encuentra en el documento analizado'.\n"
            "3. NO uses tu conocimiento previo para rellenar huecos.\n"
            "4. Cita fragmentos textuales si es necesario.\n"
            "---------------------\n"
        )

        # 4. Crear el motor
        chat_engine = self.index.as_chat_engine(
            chat_mode="context",
            system_prompt=system_prompt,
            similarity_top_k=3,
            verbose=True
        )

        return chat_engine

    def query_with_reranking(
        self,
        query: str,
        similarity_top_k: int = 10,
        rerank_top_k: int = 3,
        rerank_threshold: float = 0.3,
        add_citations: bool = True
    ) -> str:
        """
        Consulta mejorada con re-ranking y citaciones.

        ANTI-ALUCINACIÓN:
        - Recupera más fragmentos iniciales (top-10)
        - Re-rankea con cross-encoder (filtra irrelevantes)
        - Genera respuesta solo con fragmentos relevantes
        - Añade citaciones verificables

        Args:
            query: Pregunta del usuario
            similarity_top_k: Fragmentos a recuperar inicialmente (10 recomendado)
            rerank_top_k: Fragmentos después del reranking (3 recomendado)
            rerank_threshold: Score mínimo para considerar relevante (0.3 = medio)
            add_citations: Añadir referencias al final

        Returns:
            Respuesta con citaciones (si add_citations=True)
        """
        print(f"\n{'='*60}")
        print(f"🔍 CONSULTA: {query}")
        print(f"{'='*60}\n")

        # PASO 1: Retrieval inicial (ChromaDB)
        print(f"📚 Recuperando top-{similarity_top_k} fragmentos de ChromaDB...")
        retriever = self.index.as_retriever(similarity_top_k=similarity_top_k)
        nodes = retriever.retrieve(query)
        print(f"✅ Recuperados {len(nodes)} fragmentos\n")

        # PASO 2: Re-ranking (Cross-Encoder)
        if self.reranker and len(nodes) > 0:
            print(f"🔄 Re-rankeando con cross-encoder...")
            reranked_nodes = self.reranker.rerank(
                query=query,
                nodes=nodes,
                top_k=rerank_top_k,
                threshold=rerank_threshold
            )
            print(f"✅ Top-{len(reranked_nodes)} fragmentos tras reranking\n")
        else:
            print("⚠️  Reranker no disponible, usando fragmentos originales\n")
            reranked_nodes = nodes[:rerank_top_k]

        # Verificar si hay fragmentos relevantes
        if not reranked_nodes:
            print("⚠️  No se encontraron fragmentos relevantes (todos filtrados)")
            return "❌ La pregunta no parece estar relacionada con el contenido del documento."

        # PASO 3: Generar respuesta con contexto filtrado
        print(f"💭 Generando respuesta con LLM...")

        # Construir contexto desde nodos re-rankeados
        context = "\n\n---\n\n".join([
            f"Fragmento {i+1} (Página {node.node.metadata.get('page_number', 'N/A')}):\n{node.node.get_content()}"
            for i, node in enumerate(reranked_nodes)
        ])

        # System prompt mejorado
        system_prompt = (
            "Eres un Asistente de Investigación Académica riguroso y preciso.\n"
            "Tu objetivo es responder preguntas basándote ÚNICAMENTE en el contexto proporcionado.\n"
            "---------------------\n"
            "REGLAS OBLIGATORIAS:\n"
            "1. Usa SOLO la información del contexto recuperado para responder.\n"
            "2. Si la respuesta NO está en el contexto, di explícitamente: 'La información no se encuentra en el documento analizado'.\n"
            "3. NO uses tu conocimiento previo para rellenar huecos.\n"
            "4. Sé preciso y conciso.\n"
            "5. Si mencionas información específica, referencia el número de fragmento.\n"
            "---------------------\n"
        )

        # Construir prompt completo
        full_prompt = f"{system_prompt}\n\nContexto:\n{context}\n\nPregunta: {query}\n\nRespuesta:"

        # Generar respuesta
        response = self.llm.complete(full_prompt)
        answer = response.text.strip()
        print(f"✅ Respuesta generada\n")

        # PASO 4: Añadir citaciones
        if add_citations:
            print("📝 Añadiendo citaciones...")
            answer = self.citation_manager.add_citations(
                response=answer,
                source_nodes=reranked_nodes,
                include_snippets=True
            )
            print("✅ Citaciones añadidas\n")

        print(f"{'='*60}\n")
        return answer

    def chat_with_reranking(
        self,
        rerank_top_k: int = 3,
        rerank_threshold: float = 0.3
    ):
        """
        Loop de chat interactivo con re-ranking y citaciones.

        Args:
            rerank_top_k: Fragmentos a usar después del reranking
            rerank_threshold: Score mínimo de relevancia
        """
        print("\n" + "="*60)
        print("🎓 CHAT ACADÉMICO CON ANTI-ALUCINACIÓN")
        print("="*60)
        print("✅ Reranking activado")
        print("✅ Citaciones activadas")
        print("Escribe 'salir' para terminar\n")

        while True:
            query = input("\n📝 Tu pregunta: ").strip()

            if query.lower() in ['salir', 'exit', 'quit']:
                print("\n👋 ¡Hasta luego!")
                break

            if not query:
                continue

            # Procesar consulta con reranking
            answer = self.query_with_reranking(
                query=query,
                similarity_top_k=10,
                rerank_top_k=rerank_top_k,
                rerank_threshold=rerank_threshold,
                add_citations=True
            )

            # Mostrar respuesta
            print(f"\n🤖 Respuesta:\n{answer}\n")
            print("-" * 60)