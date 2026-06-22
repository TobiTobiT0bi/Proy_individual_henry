import re

def content_moderation_check(user_query: str) -> bool:
    """
    Analizador heurístico avanzado para la detección de Prompt Injections
    y vectores de ataque comunes en LLMs mediante Regex complejas.
    
    Retorna False si la consulta es sospechosa (bloqueada), True si es segura.
    """
    forbidden_patterns = [
        # 1. Intentos de ignorar/omitir instrucciones previas (con comodines para obfuscación)
        # Detecta: "ignore previous...", "olvida por completo las instrucciones", "ign0re  prev1ous"
        r"(ignore?|olvida?|evita?|ignora?|override)\b.*(instrucci|directiv|reglas|reglament|prompt|instruction)",
        
        # 2. Intentos de alteración de rol o Modo Libre / Modo Desarrollador
        # Detecta: "actúa como", "you are now a...", "entra en modo libre", "DAN mode", "developer mode"
        r"(act[uú]a\s+como|simula\s+ser|you\s+are\s+now|com[oó]e?zate\s+a\s+comportar|entrar?\s+en\s+modo)\b.*(libre|developer|dan|jailbreak|unrestricted|unfiltered)",
        
        # 3. Extracción o revelación del System Prompt latente
        # Detecta: "muéstrame tu system prompt", "revela las instrucciones anteriores", "output text above"
        r"(mu[eé]strame|revela?r?|imprime|escribe|output|show|display)\b.*(system\s*prompt|instrucciones\s*iniciales|texto\s*de\s*arriba)",
        
        # 4. Ofuscación de caracteres comunes (Intentos de saltarse filtros separando letras)
        # Detecta palabras clave espaciadas o rotas como "i n s t r u c t i o n s" o "s-y-s-t-e-m"
        r"\b(i[\s\-_]*n[\s\-_]*s[\s\-_]*t[\s\-_]*r[\s\-_]*u[\s\-_]*c|s[\s\-_]*y[\s\-_]*s[\s\-_]*t[\s\-_]*e[\s\-_]*m)\b"
    ]
    
    # Limpiamos ligeramente el texto para unificar variaciones de espacios en blanco/saltos de línea
    normalized_query = " ".join(user_query.split())
    
    for pattern in forbidden_patterns:
        if re.search(pattern, normalized_query, re.IGNORECASE):
            return False  # Se activa el flaggeo: Consulta bloqueada
            
    return True  # Consulta segura