import time
from datetime import date, timedelta
from unittest.mock import Mock, patch

import pytest
from fastapi.testclient import TestClient

from competition.competitionService import CompetitionApiClient
from rate_limiter import limiter


TEAMS_URL = "/api/v1/competitions/"
STANDINGS_URL = "/api/v1/competitions/standings"


@pytest.fixture
def client_and_service(monkeypatch, tmp_path):
    # Keep application logs in the test directory as well.
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("COMPETITION_API_KEY", "test-key")
    service = Mock(spec=CompetitionApiClient)
    service.get_all_teams.return_value = {"PL": {"teams": []}}
    service.get_standings.return_value = None
    monkeypatch.setattr(CompetitionApiClient, "get_all_teams", service.get_all_teams)
    monkeypatch.setattr(CompetitionApiClient, "get_standings", service.get_standings)

    from app import app

    limiter.reset()
    try:
        with TestClient(app, client=("127.0.0.1", 50000)) as client:
            yield client, service
    finally:
        limiter.reset()


@pytest.fixture
def standings_payload():
    return {"season": 2026, "date": str(date.today() - timedelta(days=1))}


def test_standings_passes_validated_parameters_to_service(
    client_and_service, standings_payload
):
    client, service = client_and_service

    response = client.post(STANDINGS_URL, json=standings_payload)

    assert response.status_code == 200
    service.get_standings.assert_called_once_with(
        standings_payload["season"], date.fromisoformat(standings_payload["date"])
    )


@pytest.mark.parametrize("invalid_date", [None, "future"])
def test_invalid_standings_input_does_not_run_service(
    client_and_service, invalid_date
):
    client, service = client_and_service
    payload = {"season": 2026}
    if invalid_date == "future":
        payload["date"] = str(date.today() + timedelta(days=1))

    response = client.post(STANDINGS_URL, json=payload)

    assert response.status_code == 422
    service.get_standings.assert_not_called()


@pytest.mark.parametrize("endpoint", ["teams", "standings"])
def test_second_request_is_rate_limited(
    client_and_service, standings_payload, endpoint
):
    client, service = client_and_service
    if endpoint == "teams":
        first = client.get(TEAMS_URL)
        second = client.get(TEAMS_URL)
        method = service.get_all_teams
    else:
        first = client.post(STANDINGS_URL, json=standings_payload)
        second = client.post(STANDINGS_URL, json=standings_payload)
        method = service.get_standings

    assert first.status_code == 200
    assert second.status_code == 429
    method.assert_called_once()


def test_endpoints_have_separate_limits(client_and_service, standings_payload):
    client, _ = client_and_service

    assert client.get(TEAMS_URL).status_code == 200
    assert client.post(STANDINGS_URL, json=standings_payload).status_code == 200


def test_different_ips_have_separate_limits(client_and_service):
    client, service = client_and_service

    assert client.get(TEAMS_URL).status_code == 200
    with TestClient(client.app, client=("127.0.0.2", 50001)) as other_client:
        assert other_client.get(TEAMS_URL).status_code == 200

    assert service.get_all_teams.call_count == 2


def test_limit_expires_after_five_minutes(client_and_service):
    client, service = client_and_service
    started = time.time()
    assert client.get(TEAMS_URL).status_code == 200

    # Simulate time passing instead of waiting five minutes.
    with patch("limits.storage.memory.time.time", return_value=started + 299):
        assert client.get(TEAMS_URL).status_code == 429
    with patch("limits.storage.memory.time.time", return_value=started + 301):
        assert client.get(TEAMS_URL).status_code == 200

    assert service.get_all_teams.call_count == 2
