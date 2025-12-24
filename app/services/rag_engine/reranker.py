"""
Sistema de Re-ranking para mejorar la calidad del retrieval.

PROBLEMA QUE RESUELVE:
- ChromaDB usa "bi-encoders" (similaridad coseno entre embeddings)
- Esto recupera documentos semánticamente similares, pero NO necesariamente relevantes
- Ejemplo: "machine learning" y "deep learning" son similares, pero pueden no ser relevantes para una pregunta específica

SOLUCIÓN:
- Cross-encoder re-evalúa PARES (query, documento)
- Más preciso pero más lento (por eso se usa después del retrieval inicial)
- Filtra por umbral de relevancia para evitar ruido
"""

import logging
from typing import List, Tuple, Optional
from llama_index.core.schema import NodeWithScore

logger = logging.getLogger(__name__)

try:
    from sentence_transformers import CrossEncoder
    CROSS_ENCODER_AVAILABLE = True
except ImportError:
    CROSS_ENCODER_AVAILABLE = False
    logger.warning(
        "⚠️  Cross-encoder no disponible. Instala con: pip install sentence-transformers"
    )


class SemanticReranker:
    """
    Re-ranker basado en cross-encoder para mejorar precisión del retrieval.

    ANTI-ALUCINACIÓN:
    - Filtra fragmentos con relevancia < threshold
    - Previene que contexto irrelevante llegue al LLM
    - Reduce "ruido" que podría inducir alucinaciones
    """

    def __init__(
        self,
        model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
        device: str = "cpu"
    ):
        """
        Inicializa el reranker.

        Args:
            model_name: Modelo cross-encoder a usar
                       Opciones recomendadas:
                       - "cross-encoder/ms-marco-MiniLM-L-6-v2" (rápido, ligero, inglés)
                       - "cross-encoder/ms-marco-MiniLM-L-12-v2" (más preciso, más lento)
                       - "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1" (multilenguaje)
            device: "cpu" o "cuda" (GPU)
        """
        if not CROSS_ENCODER_AVAILABLE:
            raise ImportError(
                "❌ sentence-transformers no está instalado.\n"
                "   Instala con: pip install sentence-transformers"
            )

        print(f"🔄 Cargando Cross-Encoder: {model_name}")
        self.model = CrossEncoder(model_name, device=device)
        print(f"✅ Reranker cargado en {device}")

    def rerank(
        self,
        query: str,
        nodes: List[NodeWithScore],
        top_k: int = 3,
        threshold: float = 0.0
    ) -> List[NodeWithScore]:
        """
        Re-rankea nodos recuperados por relevancia real.

        Args:
            query: Pregunta del usuario
            nodes: Nodos recuperados por ChromaDB (con scores de similaridad)
            top_k: Número de nodos a retornar después del reranking
            threshold: Score mínimo para considerar un nodo relevante
                      - 0.0 = retorna todos (no filtra)
                      - 0.3 = filtrado medio (recomendado para empezar)
                      - 0.5 = filtrado estricto (solo muy relevantes)

        Returns:
            Lista de nodos re-rankeados y filtrados
        """
        if not nodes:
            logger.warning("⚠️  No hay nodos para re-rankear")
            return []

        # Crear pares (query, documento) para el cross-encoder
        pairs = [(query, node.node.get_content()) for node in nodes]

        # Obtener scores de relevancia
        scores = self.model.predict(pairs)

        # Combinar nodos con nuevos scores
        reranked = []
        for node, score in zip(nodes, scores):
            if score >= threshold:
                # Actualizar score del nodo con el score del reranker
                node.score = float(score)
                reranked.append(node)
            else:
                logger.debug(
                    f"⛔ Fragmento filtrado (score={score:.3f} < {threshold}): "
                    f"{node.node.get_content()[:100]}..."
                )

        # Ordenar por score descendente
        reranked.sort(key=lambda x: x.score, reverse=True)

        # Retornar top-k
        top_nodes = reranked[:top_k]

        logger.info(
            f"🔄 Reranking: {len(nodes)} → {len(reranked)} (tras filtrar) → {len(top_nodes)} (top-{top_k})"
        )

        # Log de scores para debugging
        for i, node in enumerate(top_nodes, 1):
            logger.info(f"   [{i}] Score: {node.score:.3f} | Página: {node.node.metadata.get('page_number', 'N/A')}")

        return top_nodes

    def rerank_simple(
        self,
        query: str,
        documents: List[str],
        top_k: int = 3,
        threshold: float = 0.0
    ) -> List[Tuple[str, float]]:
        """
        Versión simplificada para textos planos (sin metadatos).

        Args:
            query: Pregunta del usuario
            documents: Lista de textos a re-rankear
            top_k: Número de documentos a retornar
            threshold: Score mínimo

        Returns:
            Lista de tuplas (documento, score) ordenadas por relevancia
        """
        if not documents:
            return []

        # Crear pares y obtener scores
        pairs = [(query, doc) for doc in documents]
        scores = self.model.predict(pairs)

        # Combinar y filtrar
        ranked = [(doc, float(score)) for doc, score in zip(documents, scores) if score >= threshold]

        # Ordenar y retornar top-k
        ranked.sort(key=lambda x: x[1], reverse=True)
        return ranked[:top_k]


def create_reranker(
    model_name: Optional[str] = None,
    device: str = "cpu"
) -> SemanticReranker:
    """
    Factory function para crear un reranker con configuración por defecto.

    Args:
        model_name: Modelo a usar (None = usa default)
        device: "cpu" o "cuda"

    Returns:
        Instancia de SemanticReranker
    """
    if model_name is None:
        # Default: modelo ligero y rápido
        model_name = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    return SemanticReranker(model_name=model_name, device=device)
