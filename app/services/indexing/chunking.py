"""
Sistema de Chunking Semántico para mejorar calidad del retrieval.

PROBLEMA QUE RESUELVE:
- Páginas completas como chunks (3000+ tokens) → información diluida
- Sin overlap entre chunks → pérdida de contexto en fronteras
- No respeta límites semánticos → fragmentos sin sentido

SOLUCIÓN:
- Chunks de tamaño óptimo (512 tokens recomendado)
- Overlap entre chunks (50-100 tokens)
- Múltiples estrategias: por sentencia, párrafo, semántica
- Preserva metadata (página, posición)
"""

import logging
from typing import List, Optional
from llama_index.core import Document
from llama_index.core.node_parser import (
    SentenceSplitter,
    SemanticSplitterNodeParser,
)

logger = logging.getLogger(__name__)


class SemanticChunker:
    """
    Gestor de chunking semántico para documentos académicos.

    ANTI-ALUCINACIÓN:
    - Chunks más pequeños → contexto más preciso
    - Overlap → previene pérdida de información
    - Límites semánticos → fragmentos coherentes
    """

    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        strategy: str = "sentence"
    ):
        """
        Inicializa el chunker.

        Args:
            chunk_size: Tamaño objetivo en tokens (512 recomendado para BAAI/bge)
            chunk_overlap: Tokens de overlap entre chunks (50-100 recomendado)
            strategy: Estrategia de chunking:
                     - "sentence": Por sentencias (rápido, bueno para la mayoría)
                     - "semantic": Semántico (más lento, agrupa ideas relacionadas)
                     - "paragraph": Por párrafos (simple, respeta estructura)
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.strategy = strategy

        # Validaciones
        if chunk_overlap >= chunk_size:
            raise ValueError(f"chunk_overlap ({chunk_overlap}) debe ser < chunk_size ({chunk_size})")

        if chunk_overlap < 0:
            raise ValueError(f"chunk_overlap debe ser >= 0, recibido: {chunk_overlap}")

        logger.info(
            f"🔧 Chunker configurado: strategy={strategy}, "
            f"size={chunk_size}, overlap={chunk_overlap}"
        )

    def chunk_documents(
        self,
        documents: List[Document],
        embed_model=None
    ) -> List[Document]:
        """
        Divide documentos en chunks semánticos.

        Args:
            documents: Lista de documentos a dividir
            embed_model: Modelo de embeddings (requerido si strategy="semantic")

        Returns:
            Lista de chunks como documentos con metadata preservada
        """
        if self.strategy == "sentence":
            return self._chunk_by_sentence(documents)
        elif self.strategy == "semantic":
            if embed_model is None:
                raise ValueError("embed_model es requerido para strategy='semantic'")
            return self._chunk_semantic(documents, embed_model)
        elif self.strategy == "paragraph":
            return self._chunk_by_paragraph(documents)
        else:
            raise ValueError(f"Estrategia desconocida: {self.strategy}")

    def _chunk_by_sentence(self, documents: List[Document]) -> List[Document]:
        """
        Chunking basado en sentencias (recomendado por defecto).

        Ventajas:
        - Rápido
        - Respeta límites de sentencias (no corta en medio de frase)
        - Buen balance entre tamaño y coherencia
        """
        logger.info(f"📄 Chunking {len(documents)} documentos por sentencias...")

        # Crear parser de sentencias
        splitter = SentenceSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            paragraph_separator="\n\n",
            secondary_chunking_regex="[.!?]\\s+",  # Separar por puntos, signos
        )

        # Procesar cada documento
        all_chunks = []
        for doc_idx, doc in enumerate(documents):
            # Obtener chunks (LlamaIndex retorna objetos Node)
            nodes = splitter.get_nodes_from_documents([doc])

            # Convertir Nodes a Documents con metadata enriquecida
            for chunk_idx, node in enumerate(nodes):
                chunk_doc = Document(
                    text=node.get_content(),
                    metadata={
                        **doc.metadata,  # Heredar metadata original (página, etc.)
                        "chunk_index": chunk_idx,
                        "total_chunks": len(nodes),
                        "chunk_strategy": "sentence",
                        "original_doc_index": doc_idx
                    }
                )
                all_chunks.append(chunk_doc)

        logger.info(
            f"✅ {len(documents)} documentos → {len(all_chunks)} chunks "
            f"(promedio: {len(all_chunks)/len(documents):.1f} chunks/doc)"
        )

        return all_chunks

    def _chunk_semantic(
        self,
        documents: List[Document],
        embed_model
    ) -> List[Document]:
        """
        Chunking semántico (agrupa contenido relacionado).

        Ventajas:
        - Agrupa ideas relacionadas aunque estén en párrafos diferentes
        - Mejor coherencia semántica
        - Óptimo para retrieval de conceptos

        Desventajas:
        - Más lento (calcula embeddings)
        - Requiere modelo de embeddings
        """
        logger.info(f"📄 Chunking {len(documents)} documentos semánticamente...")
        logger.warning(
            "⚠️  Chunking semántico es más lento (calcula embeddings). "
            "Usa strategy='sentence' para velocidad."
        )

        # Crear parser semántico
        splitter = SemanticSplitterNodeParser(
            buffer_size=1,  # Número de sentencias para calcular similaridad
            embed_model=embed_model,
            breakpoint_percentile_threshold=95  # Umbral para detectar cambios semánticos
        )

        # Procesar documentos
        all_chunks = []
        for doc_idx, doc in enumerate(documents):
            nodes = splitter.get_nodes_from_documents([doc])

            for chunk_idx, node in enumerate(nodes):
                chunk_doc = Document(
                    text=node.get_content(),
                    metadata={
                        **doc.metadata,
                        "chunk_index": chunk_idx,
                        "total_chunks": len(nodes),
                        "chunk_strategy": "semantic",
                        "original_doc_index": doc_idx
                    }
                )
                all_chunks.append(chunk_doc)

        logger.info(
            f"✅ {len(documents)} documentos → {len(all_chunks)} chunks semánticos"
        )

        return all_chunks

    def _chunk_by_paragraph(self, documents: List[Document]) -> List[Document]:
        """
        Chunking por párrafos (simple, respeta estructura).

        Ventajas:
        - Muy rápido
        - Respeta estructura del documento
        - Bueno para documentos bien estructurados

        Desventajas:
        - Párrafos pueden ser muy largos o muy cortos
        - Menos control sobre tamaño final
        """
        logger.info(f"📄 Chunking {len(documents)} documentos por párrafos...")

        # Usar SentenceSplitter con separador solo por párrafos
        splitter = SentenceSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            paragraph_separator="\n\n",
            secondary_chunking_regex=None,  # No dividir por sentencias
        )

        all_chunks = []
        for doc_idx, doc in enumerate(documents):
            # Dividir por párrafos primero
            paragraphs = doc.text.split("\n\n")

            for para_idx, para in enumerate(paragraphs):
                if len(para.strip()) < 50:  # Ignorar párrafos muy cortos
                    continue

                chunk_doc = Document(
                    text=para.strip(),
                    metadata={
                        **doc.metadata,
                        "chunk_index": para_idx,
                        "chunk_strategy": "paragraph",
                        "original_doc_index": doc_idx
                    }
                )
                all_chunks.append(chunk_doc)

        logger.info(
            f"✅ {len(documents)} documentos → {len(all_chunks)} chunks (párrafos)"
        )

        return all_chunks

    def get_chunk_stats(self, chunks: List[Document]) -> dict:
        """
        Calcula estadísticas de los chunks generados.

        Args:
            chunks: Lista de chunks

        Returns:
            Diccionario con estadísticas
        """
        if not chunks:
            return {}

        # Calcular tamaños (aproximado por caracteres)
        sizes = [len(chunk.text) for chunk in chunks]

        return {
            "total_chunks": len(chunks),
            "avg_size_chars": sum(sizes) / len(sizes),
            "min_size_chars": min(sizes),
            "max_size_chars": max(sizes),
            "total_chars": sum(sizes),
            "strategy": chunks[0].metadata.get("chunk_strategy", "unknown")
        }


class HybridChunker(SemanticChunker):
    """
    Chunker híbrido para documentos académicos.

    Combina estrategias:
    1. Detecta secciones (Abstract, Metodología, etc.)
    2. Aplica chunking diferenciado según sección
    3. Preserva estructura jerárquica
    """

    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 50
    ):
        super().__init__(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            strategy="sentence"  # Default interno
        )

    def chunk_documents(
        self,
        documents: List[Document],
        embed_model=None
    ) -> List[Document]:
        """
        Chunking híbrido con detección de secciones.

        Args:
            documents: Documentos a procesar
            embed_model: No usado en esta implementación

        Returns:
            Chunks con metadata de sección
        """
        logger.info(f"📄 Chunking híbrido de {len(documents)} documentos...")

        all_chunks = []

        for doc_idx, doc in enumerate(documents):
            # Detectar secciones (simplificado)
            sections = self._detect_sections(doc.text)

            # Aplicar chunking a cada sección
            for section_name, section_text in sections.items():
                # Crear documento temporal de sección
                section_doc = Document(
                    text=section_text,
                    metadata={
                        **doc.metadata,
                        "section": section_name
                    }
                )

                # Chunk la sección
                section_chunks = self._chunk_by_sentence([section_doc])

                # Añadir a lista final
                all_chunks.extend(section_chunks)

        logger.info(f"✅ {len(documents)} documentos → {len(all_chunks)} chunks híbridos")

        return all_chunks

    def _detect_sections(self, text: str) -> dict:
        """
        Detecta secciones en texto académico (simplificado).

        Args:
            text: Texto del documento

        Returns:
            Diccionario {nombre_sección: texto}
        """
        # Headers comunes en papers
        section_headers = [
            "Abstract", "Resumen",
            "Introduction", "Introducción",
            "Methodology", "Metodología",
            "Results", "Resultados",
            "Discussion", "Discusión",
            "Conclusion", "Conclusión",
            "References", "Referencias"
        ]

        # Si no hay headers, retornar todo como "body"
        sections = {"body": text}

        # Implementación simplificada: buscar headers con ##
        for line in text.split("\n"):
            if line.startswith("##"):
                # Detectar si es una sección conocida
                for header in section_headers:
                    if header.lower() in line.lower():
                        sections[header] = ""  # Placeholder
                        break

        # Para esta versión simple, retornar todo como body
        # En producción, implementar parsing completo
        return {"body": text}


def create_chunker(
    strategy: str = "sentence",
    chunk_size: int = 512,
    chunk_overlap: int = 50
) -> SemanticChunker:
    """
    Factory function para crear un chunker.

    Args:
        strategy: "sentence", "semantic", "paragraph", "hybrid"
        chunk_size: Tamaño en tokens (512 recomendado)
        chunk_overlap: Overlap en tokens (50 recomendado)

    Returns:
        Instancia de chunker

    Recomendaciones:
    - Para la mayoría: strategy="sentence", chunk_size=512, overlap=50
    - Para velocidad: strategy="paragraph", chunk_size=1024, overlap=0
    - Para precisión: strategy="semantic", chunk_size=256, overlap=100
    - Para papers: strategy="hybrid", chunk_size=512, overlap=50
    """
    if strategy == "hybrid":
        return HybridChunker(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
    else:
        return SemanticChunker(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            strategy=strategy
        )


# Presets recomendados
PRESETS = {
    "default": {
        "strategy": "sentence",
        "chunk_size": 512,
        "chunk_overlap": 50,
        "description": "Balance entre velocidad y precisión"
    },
    "fast": {
        "strategy": "paragraph",
        "chunk_size": 1024,
        "chunk_overlap": 0,
        "description": "Máxima velocidad, menos precisión"
    },
    "precise": {
        "strategy": "sentence",
        "chunk_size": 256,
        "chunk_overlap": 100,
        "description": "Máxima precisión, más chunks"
    },
    "academic": {
        "strategy": "hybrid",
        "chunk_size": 512,
        "chunk_overlap": 50,
        "description": "Optimizado para papers académicos"
    }
}


def get_preset(preset_name: str = "default") -> SemanticChunker:
    """
    Obtiene un chunker preconfigurado.

    Args:
        preset_name: "default", "fast", "precise", "academic"

    Returns:
        Chunker configurado
    """
    if preset_name not in PRESETS:
        raise ValueError(
            f"Preset desconocido: {preset_name}. "
            f"Opciones: {list(PRESETS.keys())}"
        )

    config = PRESETS[preset_name]
    logger.info(f"📦 Cargando preset '{preset_name}': {config['description']}")

    return create_chunker(
        strategy=config["strategy"],
        chunk_size=config["chunk_size"],
        chunk_overlap=config["chunk_overlap"]
    )
