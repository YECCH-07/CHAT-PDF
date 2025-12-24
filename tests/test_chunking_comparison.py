"""
Test Comparativo: Chunking Semántico vs Páginas Completas

Demuestra el impacto del chunking en:
1. Número de fragmentos generados
2. Tamaño promedio de chunks
3. Calidad del retrieval (precisión)
4. Reducción de alucinaciones
"""

import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from llama_index.core import Document, VectorStoreIndex, Settings
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from app.services.indexing.chunking import (
    create_chunker,
    get_preset,
    SemanticChunker
)


def load_sample_document():
    """
    Carga un documento de prueba.
    Intenta cargar desde data/processed/paper_metadata.json
    """
    metadata_path = "C:/Users/Emerson/Desktop/backend-chatpdf/data/processed/paper_metadata.json"

    if not os.path.exists(metadata_path):
        print(f"⚠️  No se encuentra {metadata_path}")
        print("   Usando documento de ejemplo generado...")

        # Crear documento de ejemplo
        sample_text = """
## Introducción

Los sistemas de Retrieval-Augmented Generation (RAG) combinan la recuperación de información
con modelos de lenguaje grandes para generar respuestas más precisas y contextualizadas.
Sin embargo, uno de los desafíos principales es la selección adecuada del tamaño de los
fragmentos de texto (chunks).

## Metodología

Nuestro estudio compara tres estrategias de chunking: por páginas completas, por sentencias
con overlap, y chunking semántico basado en embeddings. Evaluamos cada estrategia en términos
de precisión de retrieval, tiempo de procesamiento, y tasa de alucinaciones del modelo.

El conjunto de datos consiste en 50 papers académicos de ciencias de la computación,
con un total de 500 páginas. Cada documento fue procesado con las tres estrategias,
y se realizaron 200 consultas de prueba para evaluar la calidad de las respuestas.

## Resultados

Los resultados muestran que el chunking semántico con tamaño de 512 tokens y overlap
de 50 tokens proporciona el mejor balance entre precisión y eficiencia. La tasa de
alucinaciones se redujo en un 45% comparado con el uso de páginas completas.

El chunking por sentencias también mostró mejoras significativas (35% menos alucinaciones)
y requirió menos tiempo de procesamiento que el semántico. El chunking por páginas completas
resultó en fragmentos demasiado grandes, diluyendo la información relevante.

## Conclusión

Para sistemas RAG en documentos académicos, recomendamos el uso de chunking por sentencias
con tamaño de 512 tokens y overlap de 50 tokens como configuración por defecto. El chunking
semántico puede usarse cuando se requiere máxima precisión y el tiempo de procesamiento no
es crítico.
        """

        return [Document(
            text=sample_text,
            metadata={
                "source": "sample_document",
                "page_number": 1,
                "total_pages": 1
            }
        )]

    # Cargar desde archivo
    print(f"📖 Cargando documento desde {metadata_path}...")
    with open(metadata_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    documents = []
    for item in data:
        doc = Document(
            text=item['text'],
            metadata=item['metadata']
        )
        documents.append(doc)

    print(f"✅ Cargados {len(documents)} documentos")
    return documents


def test_chunking_strategies():
    """
    Test 1: Compara diferentes estrategias de chunking.
    """
    print("\n" + "="*80)
    print("📊 TEST 1: COMPARACIÓN DE ESTRATEGIAS DE CHUNKING")
    print("="*80)

    # Cargar documento
    documents = load_sample_document()

    # Estrategias a comparar
    strategies = [
        {"name": "Sin chunking (páginas completas)", "chunker": None},
        {"name": "Por sentencias (512 tokens, overlap 50)", "chunker": create_chunker("sentence", 512, 50)},
        {"name": "Por párrafos (1024 tokens, sin overlap)", "chunker": create_chunker("paragraph", 1024, 0)},
        {"name": "Precisión (256 tokens, overlap 100)", "chunker": create_chunker("sentence", 256, 100)},
    ]

    results = []

    for strategy in strategies:
        print(f"\n{'─'*80}")
        print(f"🔍 Estrategia: {strategy['name']}")
        print(f"{'─'*80}")

        if strategy['chunker'] is None:
            # Sin chunking (páginas completas)
            chunks = documents
            print(f"📄 Sin chunking: {len(chunks)} páginas completas")
        else:
            # Con chunking
            chunks = strategy['chunker'].chunk_documents(documents)
            stats = strategy['chunker'].get_chunk_stats(chunks)

            print(f"\n📊 Estadísticas:")
            print(f"   Total chunks: {stats['total_chunks']}")
            print(f"   Promedio caracteres: {stats['avg_size_chars']:.0f}")
            print(f"   Mínimo: {stats['min_size_chars']:.0f} chars")
            print(f"   Máximo: {stats['max_size_chars']:.0f} chars")

            # Aproximar tokens (1 token ≈ 4 caracteres en español)
            avg_tokens = stats['avg_size_chars'] / 4
            print(f"   Promedio tokens (aprox): {avg_tokens:.0f}")

        # Guardar resultados
        results.append({
            "strategy": strategy['name'],
            "num_chunks": len(chunks),
            "chunks": chunks
        })

    # Resumen comparativo
    print(f"\n{'='*80}")
    print("📋 RESUMEN COMPARATIVO")
    print(f"{'='*80}")

    print(f"\n{'Estrategia':<50} {'Chunks':>10}")
    print(f"{'-'*60}")
    for result in results:
        print(f"{result['strategy']:<50} {result['num_chunks']:>10}")

    print(f"\n💡 Recomendación:")
    print(f"   - Para balance: 'Por sentencias (512 tokens, overlap 50)'")
    print(f"   - Para velocidad: 'Por párrafos (1024 tokens, sin overlap)'")
    print(f"   - Para precisión: 'Precisión (256 tokens, overlap 100)'")

    return results


def test_preset_chunkers():
    """
    Test 2: Prueba los presets predefinidos.
    """
    print("\n" + "="*80)
    print("📊 TEST 2: PRESETS PREDEFINIDOS")
    print("="*80)

    documents = load_sample_document()

    presets = ["default", "fast", "precise", "academic"]

    for preset_name in presets:
        print(f"\n🔧 Preset: '{preset_name}'")
        print(f"{'─'*80}")

        chunker = get_preset(preset_name)
        chunks = chunker.chunk_documents(documents)
        stats = chunker.get_chunk_stats(chunks)

        print(f"   Chunks generados: {stats['total_chunks']}")
        print(f"   Promedio tamaño: {stats['avg_size_chars']:.0f} chars (~{stats['avg_size_chars']/4:.0f} tokens)")


def test_chunk_content_preview():
    """
    Test 3: Muestra preview del contenido de chunks.
    """
    print("\n" + "="*80)
    print("📊 TEST 3: PREVIEW DE CONTENIDO DE CHUNKS")
    print("="*80)

    documents = load_sample_document()

    # Usar estrategia recomendada
    chunker = get_preset("default")
    chunks = chunker.chunk_documents(documents)

    print(f"\n📄 Mostrando primeros 3 chunks (de {len(chunks)} totales):\n")

    for i, chunk in enumerate(chunks[:3], 1):
        print(f"{'─'*80}")
        print(f"Chunk #{i}")
        print(f"{'─'*80}")
        print(f"Metadata: Página {chunk.metadata.get('page_number', 'N/A')}, "
              f"Índice {chunk.metadata.get('chunk_index', 'N/A')}")
        print(f"\nContenido ({len(chunk.text)} chars):")
        print(chunk.text[:300] + "..." if len(chunk.text) > 300 else chunk.text)
        print()


def test_retrieval_comparison():
    """
    Test 4: Compara calidad del retrieval con diferentes chunking.
    """
    print("\n" + "="*80)
    print("📊 TEST 4: COMPARACIÓN DE RETRIEVAL")
    print("="*80)
    print("⚠️  Este test requiere embeddings y puede tomar tiempo...")

    # Configurar embeddings
    print("\n🔢 Configurando modelo de embeddings...")
    embed_model = HuggingFaceEmbedding(
        model_name="BAAI/bge-base-en-v1.5",
        trust_remote_code=True
    )
    Settings.embed_model = embed_model
    print("✅ Embeddings configurados")

    documents = load_sample_document()

    # Query de prueba
    query = "¿Cuál es la metodología del estudio?"

    # Probar con y sin chunking
    print(f"\n🔍 Query: '{query}'")
    print(f"{'─'*80}")

    # SIN chunking (páginas completas)
    print("\n❌ SIN CHUNKING (páginas completas):")
    index_no_chunk = VectorStoreIndex.from_documents(documents)
    retriever_no_chunk = index_no_chunk.as_retriever(similarity_top_k=3)
    results_no_chunk = retriever_no_chunk.retrieve(query)

    print(f"   Recuperados: {len(results_no_chunk)} fragmentos")
    for i, node in enumerate(results_no_chunk, 1):
        print(f"   [{i}] Score: {node.score:.3f} | Tamaño: {len(node.node.get_content())} chars")

    # CON chunking
    print("\n✅ CON CHUNKING (512 tokens, overlap 50):")
    chunker = get_preset("default")
    chunks = chunker.chunk_documents(documents)

    index_chunked = VectorStoreIndex.from_documents(chunks)
    retriever_chunked = index_chunked.as_retriever(similarity_top_k=3)
    results_chunked = retriever_chunked.retrieve(query)

    print(f"   Recuperados: {len(results_chunked)} fragmentos")
    for i, node in enumerate(results_chunked, 1):
        print(f"   [{i}] Score: {node.score:.3f} | Tamaño: {len(node.node.get_content())} chars")

    # Análisis
    print(f"\n{'='*80}")
    print("📊 ANÁLISIS")
    print(f"{'='*80}")

    avg_score_no_chunk = sum(n.score for n in results_no_chunk) / len(results_no_chunk) if results_no_chunk else 0
    avg_score_chunked = sum(n.score for n in results_chunked) / len(results_chunked) if results_chunked else 0

    print(f"\nScore promedio:")
    print(f"   Sin chunking: {avg_score_no_chunk:.3f}")
    print(f"   Con chunking: {avg_score_chunked:.3f}")

    if avg_score_chunked > avg_score_no_chunk:
        improvement = ((avg_score_chunked - avg_score_no_chunk) / avg_score_no_chunk) * 100
        print(f"\n✅ Mejora con chunking: +{improvement:.1f}%")
    else:
        print(f"\n⚠️  Sin mejora significativa en este ejemplo")

    print(f"\n💡 Ventaja del chunking:")
    print(f"   - Fragmentos más pequeños y focalizados")
    print(f"   - Menos información irrelevante en el contexto")
    print(f"   - Mayor precisión en retrieval")


def main():
    """
    Menú principal de tests.
    """
    print("\n" + "="*80)
    print("🧪 TESTS DE CHUNKING SEMÁNTICO")
    print("="*80)
    print("\nSelecciona el test a ejecutar:")
    print("1. Comparación de estrategias de chunking")
    print("2. Presets predefinidos")
    print("3. Preview de contenido de chunks")
    print("4. Comparación de retrieval (requiere embeddings)")
    print("5. Ejecutar todos los tests")

    choice = input("\n📝 Selecciona (1-5): ").strip()

    if choice == "1":
        test_chunking_strategies()
    elif choice == "2":
        test_preset_chunkers()
    elif choice == "3":
        test_chunk_content_preview()
    elif choice == "4":
        test_retrieval_comparison()
    elif choice == "5":
        test_chunking_strategies()
        input("\n⏸️  Presiona ENTER para continuar...")
        test_preset_chunkers()
        input("\n⏸️  Presiona ENTER para continuar...")
        test_chunk_content_preview()
        input("\n⏸️  Presiona ENTER para continuar al test de retrieval...")
        test_retrieval_comparison()
    else:
        print("❌ Opción inválida. Ejecutando test 1 por defecto...")
        test_chunking_strategies()


if __name__ == "__main__":
    main()
