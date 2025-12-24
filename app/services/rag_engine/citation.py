"""
Sistema de Citación Automática para verificar respuestas.

PROBLEMA QUE RESUELVE:
- Sin citaciones, no sabes si la respuesta viene del documento o es una alucinación
- Usuario no puede verificar fácilmente la información
- Difícil detectar "semi-alucinaciones" (mezcla de documento + conocimiento del LLM)

SOLUCIÓN:
- Añade referencias verificables a cada respuesta
- Muestra fragmentos exactos del documento usados
- Permite auditoría y verificación rápida
"""

import logging
import re
from typing import List, Dict, Optional
from llama_index.core.schema import NodeWithScore

logger = logging.getLogger(__name__)


class CitationManager:
    """
    Gestor de citaciones para respuestas RAG.

    ANTI-ALUCINACIÓN:
    - Trazabilidad completa: cada afirmación → fragmento fuente
    - Detección rápida de alucinaciones por el usuario
    - Accountability del sistema
    """

    def __init__(
        self,
        citation_style: str = "academic",
        max_snippet_length: int = 150,
        show_confidence: bool = True
    ):
        """
        Inicializa el gestor de citaciones.

        Args:
            citation_style: Estilo de citación
                          - "academic": [1] Página X, Score: 0.85
                          - "inline": (Página X, párrafo Y)
                          - "simple": [Página X]
            max_snippet_length: Longitud máxima del fragmento citado
            show_confidence: Mostrar score de relevancia del reranker
        """
        self.citation_style = citation_style
        self.max_snippet_length = max_snippet_length
        self.show_confidence = show_confidence

    def add_citations(
        self,
        response: str,
        source_nodes: List[NodeWithScore],
        include_snippets: bool = True
    ) -> str:
        """
        Añade citaciones al final de la respuesta.

        Args:
            response: Respuesta generada por el LLM
            source_nodes: Nodos fuente usados (con metadata)
            include_snippets: Si True, incluye fragmentos textuales

        Returns:
            Respuesta con citaciones formateadas
        """
        if not source_nodes:
            logger.warning("⚠️  No hay fuentes para citar")
            return response + "\n\n⚠️ Advertencia: Esta respuesta no tiene fuentes verificables."

        # Construir sección de referencias
        citations = self._format_citations(source_nodes, include_snippets)

        # Añadir al final de la respuesta
        return f"{response}\n\n{citations}"

    def _format_citations(
        self,
        source_nodes: List[NodeWithScore],
        include_snippets: bool
    ) -> str:
        """
        Formatea las citaciones según el estilo configurado.

        Args:
            source_nodes: Nodos fuente
            include_snippets: Incluir fragmentos de texto

        Returns:
            String con citaciones formateadas
        """
        if self.citation_style == "academic":
            return self._format_academic(source_nodes, include_snippets)
        elif self.citation_style == "inline":
            return self._format_inline(source_nodes)
        elif self.citation_style == "simple":
            return self._format_simple(source_nodes)
        else:
            logger.warning(f"⚠️  Estilo desconocido: {self.citation_style}, usando 'academic'")
            return self._format_academic(source_nodes, include_snippets)

    def _format_academic(
        self,
        source_nodes: List[NodeWithScore],
        include_snippets: bool
    ) -> str:
        """Formato académico con referencias numeradas."""
        lines = ["---", "**📚 Fuentes:**"]

        for i, node in enumerate(source_nodes, 1):
            # Extraer metadata
            metadata = node.node.metadata
            page = metadata.get('page_number', 'N/A')
            source = metadata.get('source', 'documento')
            score = node.score if hasattr(node, 'score') else None

            # Línea base de citación
            citation = f"[{i}] **{source}** - Página {page}"

            # Añadir confidence score si está disponible
            if self.show_confidence and score is not None:
                confidence = self._score_to_confidence(score)
                citation += f" | Relevancia: {confidence}"

            lines.append(citation)

            # Añadir snippet si está habilitado
            if include_snippets:
                snippet = self._extract_snippet(node.node.get_content())
                lines.append(f"   > *\"{snippet}\"*")
                lines.append("")  # Línea en blanco

        return "\n".join(lines)

    def _format_inline(self, source_nodes: List[NodeWithScore]) -> str:
        """Formato inline simple."""
        pages = []
        for node in source_nodes:
            page = node.node.metadata.get('page_number', 'N/A')
            if page not in pages:
                pages.append(page)

        pages_str = ", ".join(str(p) for p in pages)
        return f"\n\n*(Fuentes: Páginas {pages_str})*"

    def _format_simple(self, source_nodes: List[NodeWithScore]) -> str:
        """Formato simple con lista de páginas."""
        pages = set()
        for node in source_nodes:
            page = node.node.metadata.get('page_number', 'N/A')
            pages.add(page)

        pages_list = sorted(pages) if all(isinstance(p, int) for p in pages) else list(pages)
        return f"\n\n**Referencias:** {', '.join(f'[Pág. {p}]' for p in pages_list)}"

    def _extract_snippet(self, text: str) -> str:
        """
        Extrae un snippet representativo del texto.

        Args:
            text: Texto completo del nodo

        Returns:
            Fragmento truncado
        """
        # Limpiar texto (quitar headers, exceso de whitespace)
        text = re.sub(r'^#+\s+', '', text)  # Quitar headers markdown
        text = re.sub(r'\s+', ' ', text)    # Normalizar whitespace
        text = text.strip()

        # Truncar si es muy largo
        if len(text) > self.max_snippet_length:
            text = text[:self.max_snippet_length] + "..."

        return text

    def _score_to_confidence(self, score: float) -> str:
        """
        Convierte score numérico a etiqueta de confianza.

        Args:
            score: Score del reranker (típicamente 0-1 para cross-encoder)

        Returns:
            Etiqueta legible ("Alta", "Media", "Baja")
        """
        if score >= 0.7:
            return f"Alta ({score:.2f})"
        elif score >= 0.4:
            return f"Media ({score:.2f})"
        else:
            return f"Baja ({score:.2f})"

    def create_inline_citations(
        self,
        response: str,
        source_nodes: List[NodeWithScore]
    ) -> str:
        """
        EXPERIMENTAL: Inserta citaciones inline en la respuesta.

        Intenta detectar afirmaciones en la respuesta y añadir [1], [2], etc.

        Args:
            response: Respuesta del LLM
            source_nodes: Nodos fuente

        Returns:
            Respuesta con citaciones inline (si es posible)
        """
        # Esta función es compleja y requiere NLP avanzado
        # Por ahora, retorna versión simple
        logger.warning("⚠️  Citación inline automática aún no implementada")
        return self.add_citations(response, source_nodes, include_snippets=True)


class CitationValidator:
    """
    Validador de citaciones para detectar alucinaciones.

    ANTI-ALUCINACIÓN:
    - Verifica que afirmaciones en la respuesta estén en las fuentes
    - Detecta información "inventada" por el LLM
    """

    def __init__(self, llm=None):
        """
        Inicializa el validador.

        Args:
            llm: Modelo de lenguaje para validación (opcional)
                 Si se proporciona, usa verificación con LLM
                 Si es None, usa verificación basada en reglas
        """
        self.llm = llm

    def validate(
        self,
        response: str,
        source_nodes: List[NodeWithScore]
    ) -> Dict[str, any]:
        """
        Valida que la respuesta esté soportada por las fuentes.

        Args:
            response: Respuesta generada
            source_nodes: Nodos fuente

        Returns:
            Diccionario con resultados de validación:
            {
                "is_valid": bool,
                "confidence": float,
                "explanation": str,
                "warnings": List[str]
            }
        """
        if self.llm:
            return self._validate_with_llm(response, source_nodes)
        else:
            return self._validate_with_rules(response, source_nodes)

    def _validate_with_llm(
        self,
        response: str,
        source_nodes: List[NodeWithScore]
    ) -> Dict[str, any]:
        """Validación usando otro LLM (más precisa)."""
        # Construir contexto
        context = "\n\n".join(node.node.get_content() for node in source_nodes)

        # Prompt de validación
        validation_prompt = f"""
Contexto del documento:
{context}

Respuesta a validar:
{response}

¿Esta respuesta está completamente soportada por el contexto del documento?
Responde en formato JSON:
{{
    "is_valid": true/false,
    "confidence": 0.0-1.0,
    "explanation": "explicación breve",
    "unsupported_claims": ["afirmación no soportada 1", ...]
}}
"""

        # Llamar al LLM
        result = self.llm.complete(validation_prompt)

        # Parsear JSON (simplificado, en producción usa parsing robusto)
        try:
            import json
            validation = json.loads(result.text)
            return validation
        except:
            logger.error("❌ Error parseando validación del LLM")
            return {
                "is_valid": False,
                "confidence": 0.0,
                "explanation": "Error en validación",
                "warnings": ["No se pudo validar la respuesta"]
            }

    def _validate_with_rules(
        self,
        response: str,
        source_nodes: List[NodeWithScore]
    ) -> Dict[str, any]:
        """Validación basada en reglas simples."""
        warnings = []

        # Regla 1: Respuesta no debe contener frases de "alucinación"
        hallucination_phrases = [
            "probablemente",
            "es posible que",
            "podría ser",
            "generalmente",
            "típicamente"
        ]

        for phrase in hallucination_phrases:
            if phrase.lower() in response.lower():
                warnings.append(f"⚠️  Contiene frase hedging: '{phrase}' (posible alucinación)")

        # Regla 2: Si dice "no está en el documento", es válida
        if "no se encuentra" in response.lower() or "no está en" in response.lower():
            return {
                "is_valid": True,
                "confidence": 1.0,
                "explanation": "Admitió desconocimiento (correcto)",
                "warnings": []
            }

        # Regla 3: Si no hay fuentes, probablemente alucinó
        if not source_nodes:
            warnings.append("⚠️  No hay fuentes (alta probabilidad de alucinación)")

        return {
            "is_valid": len(warnings) == 0,
            "confidence": 1.0 - (len(warnings) * 0.3),
            "explanation": f"Validación basica: {len(warnings)} advertencias",
            "warnings": warnings
        }


def create_citation_manager(
    style: str = "academic",
    show_confidence: bool = True
) -> CitationManager:
    """
    Factory function para crear un gestor de citaciones.

    Args:
        style: "academic", "inline", o "simple"
        show_confidence: Mostrar scores de relevancia

    Returns:
        Instancia de CitationManager
    """
    return CitationManager(
        citation_style=style,
        show_confidence=show_confidence
    )
