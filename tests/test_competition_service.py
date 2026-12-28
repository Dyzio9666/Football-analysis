import json
from datetime import date
from unittest.mock import Mock

import pytest
import requests

import competition.competitionService as service_module


def api_response(data):
    response = Mock(spec=requests.Response)
    response.json.return_value = data
    return response


def test_get_all_teams_saves_each_league_separately(
    monkeypatch, tmp_path, api_client, team
):
    monkeypatch.setattr(service_module, "leagues", ["PL", "PD"])
    payloads = [{"teams": [team]}, {"teams": []}]
    get = Mock(side_effect=[api_response(data) for data in payloads])
    monkeypatch.setattr(service_module.requests, "get", get)

    result = api_client.get_all_teams()

    assert result == dict(zip(["PL", "PD"], payloads))
    assert get.call_count == 2
    first_request = get.call_args_list[0]
    assert first_request.args == (
        "https://api.football-data.org/v4/competitions/PL/teams",
    )
    assert first_request.kwargs["headers"] == {"X-Auth-Token": "test-key"}
    assert first_request.kwargs["params"] == {"season": 2026}
    for league, expected in zip(["PL", "PD"], payloads):
        saved = tmp_path / "teams" / league / "2026.json"
        assert json.loads(saved.read_text(encoding="utf-8")) == expected
    assert (tmp_path / "players/PL/2026/Arsenal-57.json").exists()


@pytest.mark.parametrize("failure", ["timeout", "http_error"])
def test_failed_league_is_not_saved_and_next_league_is_downloaded(
    monkeypatch, tmp_path, api_client, failure
):
    monkeypatch.setattr(service_module, "leagues", ["PL", "PD"])
    if failure == "timeout":
        failed_response = requests.Timeout("API timeout")
    else:
        failed_response = api_response({"error": "Forbidden"})
        failed_response.raise_for_status.side_effect = requests.HTTPError("403")
    data = {"teams": []}
    get = Mock(side_effect=[failed_response, api_response(data)])
    monkeypatch.setattr(service_module.requests, "get", get)

    result = api_client.get_all_teams()

    assert result == {"PD": data}
    assert not (tmp_path / "teams/PL/2026.json").exists()
    saved = tmp_path / "teams/PD/2026.json"
    assert json.loads(saved.read_text(encoding="utf-8")) == data
    assert get.call_count == 2


def test_missing_key_stops_download_before_any_request(monkeypatch, api_client):
    api_client.key = None
    get = Mock()
    monkeypatch.setattr(service_module.requests, "get", get)

    with pytest.raises(ValueError, match="COMPETITION_API_KEY"):
        api_client.get_all_teams()

    get.assert_not_called()


def test_get_standings_sends_season_and_date_and_saves_response(
    monkeypatch, tmp_path, api_client
):
    monkeypatch.setattr(service_module, "leagues", ["PL"])
    requested_date = date(2026, 12, 1)
    data = {"competition": {"code": "PL"}, "standings": [{"table": []}]}
    get = Mock(return_value=api_response(data))
    monkeypatch.setattr(service_module.requests, "get", get)

    api_client.get_standings(2026, requested_date)

    get.assert_called_once_with(
        "https://api.football-data.org/v4/competitions/PL/standings",
        headers={"X-Auth-Token": "test-key"},
        params={"season": 2026, "date": requested_date},
        timeout=30,
    )
    saved = tmp_path / "standings/PL/2026.json"
    assert json.loads(saved.read_text(encoding="utf-8")) == data
