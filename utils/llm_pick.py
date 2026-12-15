from utils.config import (
    LLM_MODEL_AGENT,
    LLM_MODEL_HIGH,
    LLM_MODEL_LOW,
    LLM_MODEL_MEDIUM,
    LLM_PROVIDER,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
)

GROQ_MODELS = {
    "low": LLM_MODEL_LOW,
    "medium": LLM_MODEL_MEDIUM,
    "high": LLM_MODEL_HIGH,
    "agent": LLM_MODEL_AGENT,
}


def pick_llm(level: str):
    """
    Picks the appropriate LLM based on the level of the question.

    Only free options are used:
      * LLM_PROVIDER=groq   (default) - open-source models on GroqCloud's free tier.
        Needs a free GROQ_API_KEY from https://console.groq.com/keys (no credit card).
      * LLM_PROVIDER=ollama - open-source models running locally via Ollama.
        No API key, no internet, no usage limits.

    Args:
        level (str): The level of the task: "low", "medium", "high" or "agent"
                     ("agent" = routing and tool calling).

    Returns:
        A LangChain chat model instance.
    """
    level = level.lower()
    if level not in GROQ_MODELS:
        raise ValueError(f"Unsupported level: {level}")

    if LLM_PROVIDER == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(model=GROQ_MODELS[level], temperature=0, max_retries=3)

    if LLM_PROVIDER == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL, temperature=0)

    raise ValueError(f"Unsupported LLM_PROVIDER: {LLM_PROVIDER} (use 'groq' or 'ollama')")


if __name__ == "__main__":
    llm_obj = pick_llm("low")
    print(llm_obj.invoke("What is the capital of France?"))
