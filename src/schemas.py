from pydantic import BaseModel, Field
from typing import List, Optional
from typing_extensions import TypedDict
class AssistantResponse(BaseModel):
    answer: str = Field(description="Respuesta concisa y directa a la pregunta del usuario.")
    confidence: float = Field(description="Estimación de confianza entre 0.0 y 1.0.")
    actions: List[str] = Field(description="Lista de acciones recomendadas a seguir.")

class QueryMetrics(BaseModel):
    query_id: str
    hashed_query: str
    hashed_response: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    latency_ms: float
    estimated_cost_usd: float

class AgentState(TypedDict):
    user_query: str
    safety_passed: bool
    llm_output: AssistantResponse
    metrics: QueryMetrics
    error: Optional[str]