# AI Customer Support Assistant CLI 🤖💼

Este proyecto implementa un asistente inteligente para agentes de soporte al cliente utilizando un flujo de trabajo estructurado en **LangGraph** y **LangChain**, con validación de datos estricta mediante **Pydantic v2** y observabilidad nativa a través de **LangSmith**.

El proyecto fue creado como parte de un entregable en el curso de AI Engineering de Henry.

## 🛠️ Requisitos y Setup

El proyecto está optimizado para configurarse e instalarse de forma automática utilizando **`uv`** (gestor de entornos ultrarrápido) y un **`Makefile`**.

1. Asegúrate de tener instalado `uv` en tu sistema.
2. Clona este repositorio y posicionate en la raíz.
3. Ejecuta el comando de autoconfiguración:
   ```bash
   make setup