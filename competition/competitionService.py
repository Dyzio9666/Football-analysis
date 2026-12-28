from Storage.LocalStorage import LocalStorage
from competition.competitionInterface import CompetitionInterface
import os
import requests
years = [2026,2025]
leagues = ["PL", "PD", "SA", "BL1", "CL"]
class CompetitionApiClient (CompetitionInterface):
    def __init__(self):
        self.url = "https://api.football-data.org/v4"
        self.key = os.environ.get("COMPETITION_API_KEY")
        self.storage =  LocalStorage()

    def get_all_mathces(self):
        data = requests.get(self.url + "/competitions/PL", headers={"x-api-key": self.key}).json()
        return data
    def get_all_teams(self):
        if not self.key:
            raise ValueError("Missing COMPETITION_API_KEY environment variable")

        season = 2026
        teams_by_league = {}
        for league in leagues:
            try:
                response = requests.get(
                    self.url + f"/competitions/{league}/teams",
                    headers={"X-Auth-Token": self.key},
                    params={"season": season},
                    timeout=30,
                )
                response.raise_for_status()
            except requests.exceptions.RequestException as e:
                print(f"Error fetching data for {league}: {e}")
                continue

            data = response.json()
            self.storage.save_data(data, league, season, type="teams")
            self.storage.save_teams(data["teams"], league, season)
            teams_by_league[league] = data
        return teams_by_league
    def get_standings(self,year,date):
        for league in leagues:
            try:
                response = requests.get(
                    self.url + f"/competitions/{league}/standings",
                    headers={"X-Auth-Token": self.key},
                    params={"season": year,"date":date},
                    timeout=30,
                )
                response.raise_for_status()
            except requests.exceptions.RequestException as e:
                print(f"Error fetching data for {league}: {e}")
                continue
            data = response.json()
            self.storage.save_data(data, league, year, type="standings")

def get_competition_service() -> CompetitionInterface:
    return CompetitionApiClient()
