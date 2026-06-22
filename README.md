# AI Customer Support Assistant CLI 🤖💼

Este proyecto implementa un asistente inteligente para agentes de soporte al cliente utilizando un flujo de trabajo estructurado en **LangGraph** y **LangChain**, con validación de datos estricta mediante **Pydantic v2** y observabilidad nativa a través de **LangSmith**.

El proyecto fue creado como parte de un entregable en el curso de AI Engineering de Henry.

## 🛠️ Requisitos y Setup

El proyecto está optimizado para configurarse e instalarse de forma automática utilizando **`uv`** (gestor de entornos ultrarrápido) y un **`Makefile`**.

1. Asegúrate de tener instalado `uv` en tu sistema.
2. Clona este repositorio y posicionate en la raíz.
3. Ejecuta el comando de autoconfiguración (utiliza bash):
   ```bash
   make setup
   ```
4. Configura las variables de entorno(**`.env`**)
   ```
   # Credenciales del Proveedor de IA
   OPENAI_API_KEY=tu_api_key_aqui

   # Configuración de Observabilidad (LangSmith)
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_ENDPOINT="[https://api.smith.langchain.com](https://api.smith.langchain.com)"
   LANGCHAIN_API_KEY=tu_api_key_de_langsmith
   LANGCHAIN_PROJECT="asistente-soporte-ia"
   ```
5. Ejecuta alguno de los comandos disponibles
   ```bash
   #Ver todos los comandos disponibles
   make help

   # Ejecutar una consulta al asistente
   make run Q="No puedo ingresar a mi cuenta, dice contraseña incorrecta"

   # Ejecutar la suite de pruebas automatizadas
   make test

   # Limpiar el entorno (cachés de Python y archivos temporales)
   make clean
   ```
## Cómo Reproducir las Métricas

Cada consulta que procesa el asistente de IA recopila métricas de rendimiento en tiempo real y las añade al archivo histórico local en metrics/metrics.json.
Datos capturados por consulta:

- **Identificación**: Un query_id único universal (UUIDv4).

- **Privacidad**: Firmas alfanuméricas criptográficas SHA-256 de la consulta y de la respuesta generada (hashed_query y hashed_response) para asegurar el cumplimiento de anonimización de datos.

- **Consumo de Tokens**: Conteo exacto (prompt_tokens, completion_tokens, total_tokens) extraído del callback nativo de OpenAI.

- **Costo y Latencia**: El costo estimado en USD según el uso del modelo y el tiempo de respuesta del servidor en milisegundos (latency_ms).

### Pasos para reproducir el flujo:

- Ejecuta múltiples consultas utilizando el comando make run Q="...".

- Dirígete a la carpeta metrics/ generada en la raíz.

- Abre el archivo metrics.json para auditar el historial estructurado de telemetría de tus ejecuciones.

- Opcionalmente, inicia sesión en tu panel web de LangSmith para visualizar el árbol de llamadas, latencias por nodo y trazabilidad gráfica completa.

## Limitaciones Conocidas

- Moderación Estática: La capa de seguridad (src/safety.py) utiliza expresiones regulares avanzadas. Aunque mitiga inyecciones de código y ocultación de caracteres de manera eficiente, carece de la comprensión semántica profunda que ofrecería un agente de IA evaluador dedicado.

- Flujo Turno Único (Single-Turn): El sistema está diseñado para operar bajo una arquitectura CLI de pregunta-respuesta aislada. Actualmente no retiene el historial de la conversación para mantener diálogos continuos con el mismo usuario.
