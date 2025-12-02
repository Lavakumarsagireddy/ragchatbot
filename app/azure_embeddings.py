from openai import AzureOpenAI
from config import (
AZURE_EMBEDDING_ENDPOINT,
AZURE_EMBEDDING_KEY,
AZURE_EMBEDDING_MODEL,
AZURE_EMBEDDING_API_VERSION,
)


# Azure OpenAI Embedding Client
client = AzureOpenAI(
api_key=AZURE_EMBEDDING_KEY,
api_version=AZURE_EMBEDDING_API_VERSION,
azure_endpoint=AZURE_EMBEDDING_ENDPOINT,
)
def get_embedding(text: str):
    response = client.embeddings.create(
    model=AZURE_EMBEDDING_MODEL,
    input=text
    )
    return response.data[0].embedding