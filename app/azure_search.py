# from azure.search.documents import SearchClient
# from azure.search.documents.indexes import SearchIndexClient
# from azure.search.documents.indexes.models import (
#     SearchIndex,
#     SimpleField,
#     SearchField,
#     SearchFieldDataType,
#     VectorSearch,
#     HnswAlgorithmConfiguration,
#     VectorSearchProfile,
# )
# from azure.core.credentials import AzureKeyCredential
# from azure.search.documents.models import VectorizedQuery
# from config import AZURE_SEARCH_URL, AZURE_SEARCH_KEY, AZURE_SEARCH_INDEX

# EMBEDDING_DIM = 1536

# credential = AzureKeyCredential(AZURE_SEARCH_KEY)

# search_client = SearchClient(
#     endpoint=AZURE_SEARCH_URL,
#     index_name=AZURE_SEARCH_INDEX,
#     credential=credential,
# )

# index_client = SearchIndexClient(
#     endpoint=AZURE_SEARCH_URL,
#     credential=credential,
# )


# def create_index_if_not_exists():
#     existing = [i.name for i in index_client.list_indexes()]

#     if AZURE_SEARCH_INDEX in existing:
#         print(f"Index '{AZURE_SEARCH_INDEX}' already exists.")
#         return

#     print(f"Creating index '{AZURE_SEARCH_INDEX}'...")

#     fields = [
#         SimpleField(name="id", type=SearchFieldDataType.String, key=True),
#         SearchField(name="content", type=SearchFieldDataType.String),
#         SimpleField(name="page", type=SearchFieldDataType.Int32),

#         SearchField(
#             name="embedding",
#             type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
#             vector_search_dimensions=EMBEDDING_DIM,
#             vector_search_profile_name="vector-profile",
#             searchable=False,
#             filterable=False,
#             facetable=False,
#             sortable=False,
#         )
#     ]

#     vector_search = VectorSearch(
#         algorithms=[
#             HnswAlgorithmConfiguration(
#                 name="hnsw-config",
#                 kind="hnsw"
#             )
#         ],
#         profiles=[
#             VectorSearchProfile(
#                 name="vector-profile",
#                 algorithm_configuration_name="hnsw-config",
#             )
#         ]
#     )

#     index = SearchIndex(
#         name=AZURE_SEARCH_INDEX,
#         fields=fields,
#         vector_search=vector_search
#     )

#     index_client.create_index(index)
#     print(f"Index '{AZURE_SEARCH_INDEX}' created successfully.")


# def upload_documents(docs: list):
#     result = search_client.upload_documents(documents=docs)

#     for r in result:
#         if not r.succeeded:
#             print("❌ FAILED:", r.key, r.error_message)

#     print(f"Uploaded {len(result)} documents.")
#     return result


# # ============================
# # FIXED VECTOR SEARCH (11.6.0)
# # ============================
# def search_query(query_embedding: list, top_k: int = 5):
#     vector_query = VectorizedQuery(
#         vector=query_embedding,
#         k_nearest_neighbors=top_k,
#         fields="embedding",
#         kind="vector",        # REQUIRED
#         exhaustive=True       # optional but safe
#     )

#     results = search_client.search(
#         search_text="",               # empty for pure vector search
#         vector_queries=[vector_query]
#     )

#     return list(results)
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    HnswAlgorithmConfiguration,
    VectorSearchProfile,
)
from azure.search.documents.models import VectorizedQuery
from azure.core.credentials import AzureKeyCredential
from config import AZURE_SEARCH_URL, AZURE_SEARCH_KEY
# import os

# AZURE_SEARCH_URL = os.getenv("AZURE_SEARCH_URL")
# AZURE_SEARCH_KEY = os.getenv("AZURE_SEARCH_KEY")

credential = AzureKeyCredential(AZURE_SEARCH_KEY)

index_client = SearchIndexClient(
    endpoint=AZURE_SEARCH_URL,
    credential=credential
)

# we will set this dynamically
search_client = None
CURRENT_INDEX = None

EMBEDDING_DIM = 1536


# ---------------------------------------------------------
# Set index locally (no update to config)
# ---------------------------------------------------------
def set_index(index_name: str):
    global CURRENT_INDEX, search_client

    CURRENT_INDEX = index_name

    search_client = SearchClient(
        endpoint=AZURE_SEARCH_URL,
        index_name=index_name,
        credential=credential
    )


# ---------------------------------------------------------
# Create index ONLY IF NOT EXISTS
# ---------------------------------------------------------
def create_index(index_name: str):
    global CURRENT_INDEX

    CURRENT_INDEX = index_name

    existing = [i.name for i in index_client.list_indexes()]

    if index_name in existing:
        return {"exists": True, "message": f"Index '{index_name}' already exists."}

    print(f"Creating new index '{index_name}'...")

    fields = [
        SimpleField(name="id", type=SearchFieldDataType.String, key=True),
        SearchField(name="content", type=SearchFieldDataType.String),
        SimpleField(name="page", type=SearchFieldDataType.Int32),
        SearchField(
            name="embedding",
            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
            vector_search_dimensions=EMBEDDING_DIM,
            vector_search_profile_name="vector-profile",
            searchable=True,
            filterable=False,
            facetable=False,
            sortable=False,
        )
    ]

    vector_search = VectorSearch(
        algorithms=[
            HnswAlgorithmConfiguration(
                name="hnsw-config",
                kind="hnsw"
            )
        ],
        profiles=[
            VectorSearchProfile(
                name="vector-profile",
                algorithm_configuration_name="hnsw-config"
            )
        ]
    )

    index = SearchIndex(
        name=index_name,
        fields=fields,
        vector_search=vector_search
    )

    index_client.create_index(index)

    return {"exists": False, "message": f"Index '{index_name}' created successfully."}


# ---------------------------------------------------------
# Upload docs
# ---------------------------------------------------------
def upload_documents(docs: list):
    result = search_client.upload_documents(documents=docs)
    return result


# ---------------------------------------------------------
# Vector search
# ---------------------------------------------------------
def search_query(embedding: list, top_k: int = 5):
    vector_query = VectorizedQuery(
        vector=embedding,
        fields="embedding",
        k_nearest_neighbors=top_k,
        kind="hybrid",
        exhaustive=True
    )

    results = search_client.search(
        search_text="",
        vector_queries=[vector_query]
    )

    return list(results)
