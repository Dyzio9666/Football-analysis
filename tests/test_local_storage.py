import json
from copy import deepcopy

import pytest

from Storage.LocalStorage import LocalStorage


def test_save_data_creates_directories_and_preserves_json(tmp_path):
    storage = LocalStorage(tmp_path)
    data = {"matches": [], "description": "Łódź", "winner": None}

    storage.save_data(data, "PL", 2026, type="matches")

    saved = tmp_path / "matches/PL/2026.json"
    assert json.loads(saved.read_text(encoding="utf-8")) == data


def test_save_teams_keeps_same_named_teams_and_squads_separate(tmp_path, team):
    storage = LocalStorage(tmp_path)
    other_team = deepcopy(team)
    other_team.update(id=58, squad=[])

    storage.save_teams([team, other_team], "PL", 2026)

    for expected in [team, other_team]:
        filename = f"Arsenal-{expected['id']}.json"
        team_file = tmp_path / "teams/PL/2026" / filename
        squad_file = tmp_path / "players/PL/2026" / filename
        assert json.loads(team_file.read_text(encoding="utf-8")) == expected
        assert json.loads(squad_file.read_text(encoding="utf-8")) == expected["squad"]


def test_saving_again_updates_the_squad_file(tmp_path, team):
    storage = LocalStorage(tmp_path)
    storage.save_teams([team], "PL", 2026)
    team["squad"].append({"id": 2, "name": "New player"})

    storage.save_teams([team], "PL", 2026)

    saved = tmp_path / "players/PL/2026/Arsenal-57.json"
    assert json.loads(saved.read_text(encoding="utf-8")) == team["squad"]


def test_missing_short_name_and_slash_in_name_are_handled(tmp_path, team):
    storage = LocalStorage(tmp_path)
    team.update(shortName=None, name="Club / City")

    storage.save_teams([team], "PL", 2026)

    saved = tmp_path / "teams/PL/2026/Club _ City-57.json"
    assert json.loads(saved.read_text(encoding="utf-8")) == team


def test_write_failure_is_reported(tmp_path):
    blocked_directory = tmp_path / "blocked"
    blocked_directory.write_text("This is a file, not a directory")
    storage = LocalStorage(blocked_directory)

    with pytest.raises(OSError, match="Could not save JSON"):
        storage.save_data({}, "PL", 2026, type="teams")
