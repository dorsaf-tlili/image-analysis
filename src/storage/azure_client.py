"""Azure Blob Storage client for image data access."""
from typing import Iterator, BinaryIO, Optional
import io
from azure.storage.blob import BlobServiceClient, ContainerClient
from azure.identity import DefaultAzureCredential
from loguru import logger

from ..config.settings import Settings


class AzureStorageClient:
    """Azure Blob Storage client with dependency injection support."""
    
    def __init__(self, settings: Settings):
        """Initialize Azure storage client."""
        self.settings = settings
        self._container_client: Optional[ContainerClient] = None
        self._initialize_client()
    
    def _initialize_client(self) -> None:
        """Initialize the blob service and container clients."""
        try:
            if self.settings.azure_storage_connection_string:
                blob_service_client = BlobServiceClient.from_connection_string(
                    self.settings.azure_storage_connection_string
                )
            else:
                credential = DefaultAzureCredential()
                blob_service_client = BlobServiceClient(
                    account_url=f"https://{self.settings.azure_storage_account_name}.blob.core.windows.net",
                    credential=credential
                )
            
            self._container_client = blob_service_client.get_container_client(
                self.settings.azure_storage_container_name
            )
            
            logger.info(f"Connected to container: {self.settings.azure_storage_container_name}")
            
        except Exception as e:
            logger.error(f"Failed to initialize Azure storage client: {e}")
            raise
    
    def list_image_blobs(self, folder_prefix: str = "images/test") -> Iterator[str]:
        """List all image blob names in the container with optional folder prefix."""
        if not self._container_client:
            raise RuntimeError("Container client not initialized")
        
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp', '.tif'}
        
        try:
            blob_list = self._container_client.list_blobs(name_starts_with=folder_prefix)
            for blob in blob_list:
                if any(blob.name.lower().endswith(ext) for ext in image_extensions):
                    yield blob.name
                    
        except Exception as e:
            logger.error(f"Failed to list blobs: {e}")
            raise
    
    def download_blob(self, blob_name: str) -> BinaryIO:
        """Download a blob and return as binary stream."""
        if not self._container_client:
            raise RuntimeError("Container client not initialized")
        
        try:
            blob_client = self._container_client.get_blob_client(blob_name)
            blob_data = blob_client.download_blob().readall()
            return io.BytesIO(blob_data)
            
        except Exception as e:
            logger.error(f"Failed to download blob {blob_name}: {e}")
            raise
    
    def get_blob_size(self, blob_name: str) -> int:
        """Get the size of a blob in bytes."""
        if not self._container_client:
            raise RuntimeError("Container client not initialized")
        
        try:
            blob_client = self._container_client.get_blob_client(blob_name)
            properties = blob_client.get_blob_properties()
            return properties.size
            
        except Exception as e:
            logger.error(f"Failed to get blob size for {blob_name}: {e}")
            raise