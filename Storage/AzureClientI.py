from typing import Protocol, Never


class AzureClientI(Protocol):
    def upload(self,path : str ,data : bytes) -> None:
        ...