from typing import Protocol


class CompetitionInterface(Protocol):

    def get_all_mathces(self):
        ...
    def get_all_teams(self):
        ...
    def get_standings(self,year,date):
        ...