from unittest.mock import create_autospec

import pytest
import requests

from competition.competitionService import CompetitionApiClient
from Storage.AzureDataLakeStorage import AzureDataLakeStorage
from Storage.LocalStorage import LocalStorage


@pytest.fixture(autouse=True)
def mock_azure_storage(monkeypatch):
    storage = create_autospec(AzureDataLakeStorage, instance=True, spec_set=True)
    # Replace the constructor where LocalStorage uses it, before creating clients.
    monkeypatch.setattr("Storage.LocalStorage.AzureDataLakeStorage", lambda: storage)
    return storage


@pytest.fixture(autouse=True)
def block_real_api_requests(monkeypatch):
    def blocked_request(*args, **kwargs):
        raise AssertionError("Tests must use a simulated API response")

    monkeypatch.setattr(requests.sessions.Session, "request", blocked_request)


@pytest.fixture
def team():
    return {
        "id": 57,
        "name": "Arsenal FC",
        "shortName": "Arsenal",
        "squad": [{"id": 1, "name": "Łukasz Kowalski"}],
    }


@pytest.fixture
def api_client(monkeypatch, tmp_path):
    monkeypatch.setenv("COMPETITION_API_KEY", "test-key")
    client = CompetitionApiClient()
    client.storage = LocalStorage(tmp_path)
    return client
