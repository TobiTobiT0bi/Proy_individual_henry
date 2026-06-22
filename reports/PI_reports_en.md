# Reporte Técnico: Asistente de Soporte al Cliente con IA

## 1. Descripción General de la Arquitectura
El sistema está diseñado como un pipeline de ejecución de estados modular y determinista utilizando **LangGraph** y **LangChain**. El flujo de trabajo se gestiona mediante un grafo de estados (`StateGraph`) gobernado por un tipo explícito `AgentState`.

1. **Capa de Seguridad (`safety_node`)**: Actúa como un guardrail en el punto de entrada, evaluando heurísticamente la consulta del usuario antes de asignar recursos de cómputo del LLM.
2. **Capa de Inferencia (`assistant_node`)**: Utiliza `ChatOpenAI` integrado con la funcionalidad de **Estructuración Estricta de Salidas de Pydantic** (`with_structured_output`), garantizando que el payload JSON final sea infalible para los sistemas que consuman el servicio (*downstream*).
3. **Framework de Observabilidad e Historial**: Emplea el callback contextual nativo de LangChain `get_openai_callback()` para extraer el gasto atómico de tokens y telemetría en tiempo real, mientras transmite de forma asíncrona las trazas completas de ejecución a la plataforma web **LangSmith**.

## 2. Estrategia de Ingeniería de Prompts (Prompt Engineering)
El motor central emplea una metodología híbrida de **Few-Shot + Cadena de Pensamiento (Chain-of-Thought - CoT)** configurada dentro de `prompts/main_prompt.txt`.
- **Cadena de Pensamiento (CoT)**: Instrucciones explícitas obligan al modelo a analizar de forma secuencial la gravedad del problema, los desencadenantes de acciones del sistema y los vectores de empatía del agente antes de fabricar la respuesta final.
- **Few-Shot**: Se proporcionan plantillas JSON estructurales escapadas (`{{ ... }}`) como contexto para guiar la generación estadística hacia pesos de confianza confiables y esquemas JSON deterministas.

## 3. Gestión de Seguridad y Anonimización de Datos
La gobernanza de seguridad se maneja de forma nativa mediante un enfoque de defensa en profundidad:
- **Filtro de Inyecciones**: `src/safety.py` utiliza análisis algorítmico por expresiones regulares enfocado en detectar mutaciones de cadenas asociadas con ataques de *Prompt Injection* y jailbreaks (ej. *"ignore previous instructions"*). Si se activa, el grafo aborta la ejecución inmediatamente, evitando el gasto de tokens.
- **Anonimización Criptográfica**: Para cumplir con los estándares de privacidad de la industria, las métricas persistidas no almacenan datos en texto plano. Cada consulta genera un identificador único (UUIDv4) y aplica el algoritmo criptográfico **SHA-256** para generar firmas hash deterministas de 64 caracteres tanto de la consulta del usuario (`hashed_query`) como del JSON de respuesta (`hashed_response`).

## 4. Métricas y Payload de Ejemplo
Cada ejecución exitosa registra su rendimiento en el archivo histórico local `metrics/metrics.json`.

### Ejemplo de Salida para Sistemas Downstream:
```json
{
  "answer": "El usuario indica que olvidó su contraseña y no puede ingresar a la plataforma.",
  "confidence": 0.95,
  "actions": [
    "Guiar al usuario a la sección de recuperar contraseña.",
    "Verificar que el correo electrónico ingresado sea el correcto."
  ]
} 
```

### Ejemplo de Salida para Sistemas Downstream:
```json
{
  "query_id": "4a7b8c9d-1e2f-3a4b-5c6d-7e8f9a0b1c2d",
  "hashed_query": "8f434a3114a844970b8655fa6dcf7b2b0cfcfbf7a5d3f23ee79148b1111623ff",
  "hashed_response": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  "prompt_tokens": 182,
  "completion_tokens": 74,
  "total_tokens": 256,
  "latency_ms": 1420.5,
  "estimated_cost_usd": 0.000071
}
```
## 5. Posible mejora: Validación de Confianza Dinámica (Auto-Corrección del Grafo)
Una mejora simple pero muy potente a nivel arquitectónico es añadir un nodo de validación de confianza. Actualmente, el LLM calcula un score de confianza (confidence) entre 0.0 y 1.0, pero si este es muy bajo, la respuesta se entrega de todos modos.

### En qué consiste:
Si el nodo assistant_node devuelve una confianza inferior a un umbral (por ejemplo, 0.6), en lugar de terminar la ejecución, el grafo redirige el flujo de forma condicional hacia un nuevo nodo llamado retry_node. Este nodo vuelve a formular la consulta con un prompt más estricto o agrega una advertencia para que el LLM corrija su criterio, automatizando el control de calidad interno antes de que la respuesta llegue al operador.