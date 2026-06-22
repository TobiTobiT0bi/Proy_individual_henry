from pydantic import BaseModel, Field
from typing import List
class AssistantResponse(BaseModel):
    answer: str = Field(description="Respuesta concisa y directa a la pregunta del usuario.")
    confidence: float = Field(description="Estimación de confianza entre 0.0 y 1.0.")
    actions: List[str] = Field(description="Lista de acciones recomendadas a seguir.")

class QueryMetrics(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    latency_ms: float
    estimated_cost_usd: float