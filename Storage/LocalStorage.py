import json
import re
from pathlib import Path

from Storage.AzureDataLakeStorage import AzureDataLakeStorage


class LocalStorage:
    def __init__(self, base_path: Path | None = None):
        self.base_path = (
            Path(base_path)
            if base_path is not None
            else Path(__file__).resolve().parent.parent / "data"
        )
        self.azure_storage = AzureDataLakeStorage()

    def save_data(self, data, league: str, year: int, type: str):
        data_path = self.base_path / type / league / f"{year}.json"
        self._write_json(data_path, data)

    def save_teams(self, teams: list[dict], league: str, year: int):
        for team in teams:
            data_path = (
                self.base_path / "teams" / league / str(year)
                / self._team_filename(team)
            )
            self._write_json(data_path, team)
            self.save_players(team, league, year)

    def save_players(self, team: dict, league: str, year: int):
        data_path = (
            self.base_path / "players" / league / str(year)
            / self._team_filename(team)
        )
        self._write_json(data_path, team["squad"])

    def _team_filename(self, team: dict) -> str:
        name = team.get("shortName") or team["name"]
        safe_name = re.sub(r"[^\w .-]", "_", name).strip(" .") or "team"
        return f"{safe_name}-{team['id']}.json"

    def _write_json(self, data_path: Path, data):
        content = json.dumps(data, ensure_ascii=False, indent=2)

        try:
            data_path.parent.mkdir(parents=True, exist_ok=True)
            data_path.write_text(content, encoding="utf-8")
        except OSError as error:
            raise OSError(f"Could not save JSON to {data_path}: {error}") from error
        blob_path = data_path.relative_to(self.base_path).as_posix()
        self.azure_storage.upload(str(blob_path), content.encode("utf-8"))