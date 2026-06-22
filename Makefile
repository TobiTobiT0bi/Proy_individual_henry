.PHONY: setup run test clean metrics-summary help

PYTHON_EXEC = uv run env PYTHONPATH=. python

help:
	@echo "========================================================================"
	@echo "COMANDOS DISPONIBLES PARA EL PROYECTO ASISTENTE DE IA"
	@echo "========================================================================"
	@echo "  make setup             - Inicializa entorno, venv e instala dependencias con uv"
	@echo "  make run Q=\"texto\"   - Ejecuta el asistente CLI con una consulta del usuario"
	@echo "  make test              - Ejecuta los tests automatizados vía pytest"
	@echo "  make metrics-summary   - Muestra las últimas métricas guardadas"
	@echo "  make clean             - Elimina archivos basura y cachés (__pycache__, etc.)"
	@echo "========================================================================"

setup:
	@echo "Inicializando entorno virtual con uv..."
	uv venv
	@echo "Instalando dependencias desde requirements.txt..."
	uv pip install -r requirements.txt
	@if [ ! -f .env ]; then cp .env.example .env && echo "📝 Archivo .env creado. Por favor añade tus API keys."; fi
	@echo "Entorno autoconfigurado con éxito."

run:
	@if [ -z "$(Q)" ]; then \
		echo "Error: Debes pasar una consulta. Uso: make run Q=\"Tu pregunta aquí\""; \
		exit 1; \
	fi
	@$(PYTHON_EXEC) src/run_query.py "$(Q)"

test:
	@echo "Ejecutando tests unitarios y de integración..."
	uv run env PYTHONPATH=. pytest -v tests/

metrics-summary:
	@if [ -f metrics/metrics.json ]; then \
		echo "Últimas métricas registradas en metrics/metrics.json:"; \
		cat metrics/metrics.json | tail -n 20; \
	else \
		echo "No se encontraron métricas. Ejecuta primero una consulta con 'make run Q=\"...\"'"; \
	fi

clean:
	@echo "Limpiando archivos temporales..."
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	@echo "Repositorio limpio."