import os
from functools import lru_cache
from langchain_openai import ChatOpenAI


@lru_cache()
def get_llm(model: str = None, temperature: float = 0.7):
    model = model or os.getenv("DEFAULT_MODEL", "gpt-4o-mini")
    return ChatOpenAI(
        model=model,
        temperature=temperature,
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_api_base=os.getenv("OPENAI_BASE_URL"),
    )
