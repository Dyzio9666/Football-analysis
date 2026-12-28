from competition.competitionInterface import CompetitionInterface
import os

class CompetitionApiClient (CompetitionInterface):
    def __init__(self, url: str):
        self.url = url
        self.key = os.environ.get("COMPETITION_API_KEY")
