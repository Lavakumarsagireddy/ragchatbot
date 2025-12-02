from azure.storage.blob import BlobServiceClient
from config import AZURE_BLOB_CONNECTION_STRING, AZURE_BLOB_CONTAINER

blob_client = BlobServiceClient.from_connection_string(AZURE_BLOB_CONNECTION_STRING)
container_client = blob_client.get_container_client(AZURE_BLOB_CONTAINER)
def upload_to_blob(file_name: str, data: bytes):
    blob = container_client.upload_blob(file_name, data, overwrite=True)
    return blob.url