from collections import defaultdict, deque
from typing import List, Dict, Tuple

# session_id -> deque of (user_msg, assistant_msg)
conversation_memory: Dict[str, deque] = defaultdict(lambda: deque(maxlen=5))

def add_to_memory(session_id: str, user_msg: str, assistant_msg: str):
    conversation_memory[session_id].append((user_msg, assistant_msg))

def get_memory_context(session_id: str) -> str:
    memory = conversation_memory.get(session_id, [])
    if not memory:
        return ""
    context = "Previous conversation:\n"
    for user, assistant in memory:
        context += f"User: {user}\nAssistant: {assistant}\n"
    return context

def clear_memory(session_id: str):
    if session_id in conversation_memory:
        conversation_memory[session_id].clear()