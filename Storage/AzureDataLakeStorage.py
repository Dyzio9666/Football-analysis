from typing import Never

from Storage.AzureClientI import AzureClientI
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

class AzureDataLakeStorage(AzureClientI):
    def __init__(self):
        self.account_url = "https://footballanalytics67.blob.core.windows.net"
        self.credential = DefaultAzureCredential()
        self.client = BlobServiceClient(
            account_url=self.account_url, credential=self.credential
        )
        self.container = self.client.get_container_client("bronze")
    def upload(self,path : str ,data : bytes) -> None:
        self.container.upload_blob(name=path, data=data, overwrite=True)
