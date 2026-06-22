import time
import json
import os
import uuid
import hashlib
from src.config import MODEL
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_community.callbacks import get_openai_callback
from src.schemas import AgentState, AssistantResponse, QueryMetrics
from src.safety import content_moderation_check
from src.config import logger

with open("prompts/main_prompt.txt", "r", encoding="utf-8") as f:
    PROMPT_TEMPLATE = f.read()

def safety_node(state: AgentState) -> Dict[str, Any]:
    logger.info("Nodo [Safety]: validando consulta del usuario...")
    is_safe = content_moderation_check(state.get("user_query"))

    if not is_safe:
        logger.warning("Nodo [Safety] ¡ALERTA! Intento de Prompt Injection detectado.")
        logger.warning("Nodo [Safety]: Consulta bloqueada por políticas de seguridad.")
        return {
            "safety_passed": False, 
            "error": "Query blocked by safety guardrails."
        }
    logger.info("[Nodo: Safety] Control de moderación aprobado. Pasando al asistente.")
    
def assistant_node(state: AgentState) -> Dict[str, Any]:
    if not state.get("safety_passed", True):
        return {}
    
    logger.info("[Nodo: Assistant] Invocando ChatOpenAI con output estructurado.")
    llm = ChatOpenAI(model=MODEL, temperature=0.2).with_structured_output(AssistantResponse, include_raw=True)

    prompt = PromptTemplate.from_template(PROMPT_TEMPLATE)
    chain = prompt | llm
    
    start_time = time.time()
          
    with get_openai_callback() as cb:
        raw_response: AssistantResponse = chain.invoke({"user_input": state["user_query"]})

    end_time = time.time()
    latency_ms = (end_time - start_time) * 1000
    
    prompt_tokens = cb.prompt_tokens
    completion_tokens = cb.completion_tokens
    total_tokens = cb.total_tokens
    estimated_cost_usd = cb.total_cost

    parsed_output = raw_response["parsed"].model_dump()
    logger.info("[Nodo: Assistant] Respuesta de la IA parseada exitosamente con Pydantic.")

    query_id = str(uuid.uuid4())
    hashed_query = hashlib.sha256(state["user_query"].encode("utf-8")).hexdigest()
    response_str = json.dumps(parsed_output, ensure_ascii=False)
    hashed_response = hashlib.sha256(response_str.encode("utf-8")).hexdigest()

    metrics: QueryMetrics = {
        "query_id": query_id,
        "hashed_query": hashed_query,
        "hashed_response": hashed_response,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "latency_ms": round(latency_ms, 2),
        "estimated_cost_usd": round(estimated_cost_usd, 6),
    }

    save_metrics_to_file(metrics)
    logger.info(f"[METRICAS] UUID {query_id[:8]} generado. Datos anonimizados con SHA-256 y guardados.")

    return {
        "llm_output": parsed_output,
        "metrics": metrics,
    }

def route_after_safety(state: AgentState):
    if state.get("safety_passed") is False:
        return END
    return "assistant_node"

workflow = StateGraph(AgentState)

workflow.add_node("safety_node", safety_node)
workflow.add_node("assistant_node", assistant_node)

workflow.set_entry_point("safety_node")
workflow.add_conditional_edges("safety_node", route_after_safety)
workflow.add_edge("assistant_node", END)

app = workflow.compile()
    
def save_metrics_to_file(metrics: QueryMetrics):
    os.makedirs("metrics", exist_ok=True)
    filepath = "metrics/metrics.json"

    data = []
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            try: data = json.load(f)
            except: pass
    
    data.append(metrics)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def run_support_agent(user_query: str) -> Dict[str, Any]:
    initial_state = {
        "user_query": user_query,
        "safety_passed": True,
        "llm_output": None,
        "metrics": None,
        "error": None
    }
    
    final_output = app.invoke(initial_state)
    
    if final_output.get("error"):
        return {"error": final_output["error"]}
        
    return {
        "llm_response": final_output["llm_output"],
        "metrics": final_output["metrics"]
    }


