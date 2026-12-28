from typing import Protocol


class CompetitionInterface(Protocol):

    def get_all_mathces(self):
        ...
    