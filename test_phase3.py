import asyncio
import sys
from app.services.rag_engine.chat_service import AcademicChatService

# Fix encoding for Windows terminal
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

async def main():
    print("--- INICIANDO SISTEMA DE CHAT ACADÉMICO (FASE 3) ---")
    
    try:
        # 1. Inicializar el servicio
        chat_service = AcademicChatService()
        chat_engine = chat_service.get_chat_engine()
        
        print("\n✅ Sistema listo. Escribe 'salir' para terminar.")
        print("🤖 Asistente: Hola, he leído tu paper. Hazme una pregunta técnica sobre él.")

        # 2. Bucle de Chat en Consola
        while True:
            user_input = input("\n👤 Tú: ")
            if user_input.lower() in ["salir", "exit", "quit"]:
                print("👋 Cerrando sesión.")
                break
            
            # 3. Generar respuesta (Streaming para que se vea como escribe)
            response = chat_engine.stream_chat(user_input)
            
            print("🤖 Asistente: ", end="")
            for token in response.response_gen:
                print(token, end="", flush=True)
            print("\n")
            
            # (Opcional) Ver qué fuentes usó para responder
            # print(f"\n[Fuentes consultadas: {len(response.source_nodes)} fragmentos]")

    except Exception as e:
        print(f"❌ Error en el chat: {e}")

if __name__ == "__main__":
    asyncio.run(main())
