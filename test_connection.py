from pathlib import Path

from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient


account_url = "https://footballanalytics67.blob.core.windows.net"
season = 2026
data_path = Path(__file__).resolve().parent / "data"
source_path = data_path / "teams" / "PL" / str(season)

credential = DefaultAzureCredential()

client = BlobServiceClient(
    account_url=account_url, credential=credential
)

container = client.get_container_client("bronze")

print(container.get_container_properties())
for team_path in sorted(source_path.rglob("*.json")):
    blob_path = team_path.relative_to(data_path).as_posix()
    with team_path.open("rb") as file:
        container.upload_blob(
            name=blob_path,
            data=file,
            overwrite=True,
        )
    print(f"Uploaded {team_path.name} to {container.url}/{blob_path}")
