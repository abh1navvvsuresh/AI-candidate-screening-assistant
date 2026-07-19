from llm.ollama_client import OllamaClient

client = OllamaClient()

response = client.generate(
    "Reply only with: Ollama is connected successfully."
)

print(response)