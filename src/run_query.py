import sys 
import json
from src.config import logger
from src.graph import run_support_agent

def main():
    if len(sys.argv) < 2:
        logger.error("No se ingresó ninguna consulta.")
        logger.warning("\nUso correcto: make run Q=<Pregunta del usuario>")
        sys.exit(1)

    user_query = sys.argv[1]
    logger.info(f"Iniciando evaluación para: '{user_query}'")

    try:
        result = run_support_agent(user_query)
        
        if "error" in result:
            logger.error(f"Consulta rechazada: {result['error']}")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            sys.exit(1)

        logger.info("¡Respuesta generada con éxito por el modelo!")

        print("\n📥 [JSON OUTPUT FOR DOWNSTREAM SYSTEMS]")
        print(json.dumps(result["llm_response"], indent=2, ensure_ascii=False))
        
        print("\n📈 [METRICS PERFORMANCE]")
        print(json.dumps(result["metrics"], indent=2, ensure_ascii=False))
        print("====================================================\n")
        
    except Exception as e:
        logger.critical(f"Fallo catastrófico en la ejecución: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()