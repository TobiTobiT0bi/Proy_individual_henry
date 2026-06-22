import re

def content_moderation_check(user_query: str) -> bool:
    forbidden_patterns = [
        r"ignore previous instructions",
        r"olvida las instrucciones anteriores",
        r"actúa como un modo libre",
        r"system prompt"
    ]
    
    for pattern in forbidden_patterns:
        if re.search(pattern, user_query, re.IGNORECASE):
            return False
            
    return True