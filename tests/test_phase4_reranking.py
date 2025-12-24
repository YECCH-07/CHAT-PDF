"""
FASE 4: Chat con Re-ranking y Citaciones (ANTI-ALUCINACIÓN)

Este test demuestra las mejoras implementadas:
1. Re-ranking con cross-encoder (filtra fragmentos irrelevantes)
2. Citaciones automáticas (verificación de fuentes)
3. Detección de preguntas fuera de contexto

MEJORAS vs FASE 3:
- Recupera top-10 iniciales, rerank a top-3 → mejor precisión
- Cada respuesta tiene referencias verificables
- Filtra fragmentos con baja relevancia (threshold=0.3)
"""

import sys
import os

# Añadir el directorio raíz al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.rag_engine.chat_service import AcademicChatService


def test_single_query():
    """
    Test de una sola consulta con análisis detallado.
    """
    print("\n" + "="*80)
    print("📊 TEST 1: CONSULTA ÚNICA CON RERANKING Y CITACIONES")
    print("="*80)

    # Inicializar servicio
    print("\n🚀 Inicializando servicio de chat con anti-alucinación...")
    service = AcademicChatService(
        ollama_model="llama3.1:8b"
    )

    # Pregunta de prueba
    query = "¿Cuál es la metodología utilizada en el estudio?"

    # Ejecutar consulta con reranking
    print("\n🔍 Ejecutando consulta con reranking...\n")
    answer = service.query_with_reranking(
        query=query,
        similarity_top_k=10,      # Recuperar 10 iniciales
        rerank_top_k=3,           # Quedarse con top-3 tras reranking
        rerank_threshold=0.3,     # Score mínimo de 0.3
        add_citations=True        # Añadir referencias
    )

    # Mostrar resultado
    print("\n" + "="*80)
    print("📝 RESULTADO FINAL:")
    print("="*80)
    print(answer)
    print("\n" + "="*80)


def test_comparison():
    """
    Test comparativo: con vs sin reranking.
    """
    print("\n" + "="*80)
    print("📊 TEST 2: COMPARACIÓN CON VS SIN RERANKING")
    print("="*80)

    service = AcademicChatService(ollama_model="llama3.1:8b")
    query = "¿Qué resultados principales obtuvieron?"

    # Sin reranking (método tradicional)
    print("\n❌ SIN RERANKING (Fase 3):")
    print("-" * 80)
    chat_engine = service.get_chat_engine()
    response_old = chat_engine.chat(query)
    print(response_old.response)

    # Con reranking (nuevo método)
    print("\n\n✅ CON RERANKING + CITACIONES (Fase 4):")
    print("-" * 80)
    response_new = service.query_with_reranking(
        query=query,
        similarity_top_k=10,
        rerank_top_k=3,
        rerank_threshold=0.3,
        add_citations=True
    )
    print(response_new)


def test_out_of_context():
    """
    Test de pregunta fuera de contexto (debería filtrar todos los fragmentos).
    """
    print("\n" + "="*80)
    print("📊 TEST 3: PREGUNTA FUERA DE CONTEXTO")
    print("="*80)

    service = AcademicChatService(ollama_model="llama3.1:8b")

    # Pregunta obviamente fuera del paper
    query = "¿Cómo cocinar pasta carbonara?"

    print(f"\n🔍 Pregunta fuera de contexto: {query}\n")
    answer = service.query_with_reranking(
        query=query,
        similarity_top_k=10,
        rerank_top_k=3,
        rerank_threshold=0.5,  # Threshold más alto para este test
        add_citations=True
    )

    print("\n📝 Respuesta esperada: 'No relacionado con el documento'")
    print(f"📝 Respuesta obtenida:\n{answer}")


def test_interactive_chat():
    """
    Test de chat interactivo con todas las mejoras.
    """
    print("\n" + "="*80)
    print("📊 TEST 4: CHAT INTERACTIVO")
    print("="*80)

    service = AcademicChatService(ollama_model="llama3.1:8b")

    # Ejecutar chat interactivo
    service.chat_with_reranking(
        rerank_top_k=3,
        rerank_threshold=0.3
    )


def main():
    """
    Ejecuta los tests según la selección del usuario.
    """
    print("\n" + "="*80)
    print("🧪 FASE 4: TESTS DE RE-RANKING Y CITACIONES")
    print("="*80)
    print("\nSelecciona el test a ejecutar:")
    print("1. Consulta única con análisis detallado")
    print("2. Comparación: con vs sin reranking")
    print("3. Test de pregunta fuera de contexto")
    print("4. Chat interactivo (recomendado)")
    print("5. Ejecutar todos los tests")

    choice = input("\n📝 Selecciona (1-5): ").strip()

    if choice == "1":
        test_single_query()
    elif choice == "2":
        test_comparison()
    elif choice == "3":
        test_out_of_context()
    elif choice == "4":
        test_interactive_chat()
    elif choice == "5":
        print("\n🚀 Ejecutando todos los tests...\n")
        test_single_query()
        input("\n⏸️  Presiona ENTER para continuar al test 2...")
        test_comparison()
        input("\n⏸️  Presiona ENTER para continuar al test 3...")
        test_out_of_context()
        input("\n⏸️  Presiona ENTER para continuar al test 4 (chat interactivo)...")
        test_interactive_chat()
    else:
        print("❌ Opción inválida. Ejecutando chat interactivo por defecto...")
        test_interactive_chat()


if __name__ == "__main__":
    main()
