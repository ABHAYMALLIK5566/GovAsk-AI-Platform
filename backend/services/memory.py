from collections import deque
from typing import List

from llama_index.core.llms import ChatMessage, MessageRole

from config import settings

class ConversationMemory:
    def __init__(self, max_turns: int = settings.MEMORY_TURNS):
        self._turns: deque = deque(maxlen=max_turns)

    def add(self, question: str, answer: str) -> None:
        self._turns.append((question, answer))

    def get_history(self) -> List[ChatMessage]:
        messages = []
        for user_msg, assistant_msg in self._turns:
            messages.append(ChatMessage(role=MessageRole.USER, content=user_msg))
            messages.append(ChatMessage(role=MessageRole.ASSISTANT, content=assistant_msg))
        return messages

    def clear(self) -> None:
        self._turns.clear()

    def __len__(self) -> int:
        return len(self._turns)
