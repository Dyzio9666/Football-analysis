import datetime

from fastapi import APIRouter
from  typing import  Annotated

from fastapi.params import Depends
from pydantic import BaseModel, PastDate

from competition.competitionInterface import CompetitionInterface
from competition.competitionService import get_competition_service as get_com
router = APIRouter()


class StandingsRequest(BaseModel):
    #  year
    season: int
    # data of the standings
    date : PastDate
@router.get("/")
def get_teams(service : Annotated[CompetitionInterface,Depends(get_com)]):
    return service.get_all_teams()
@router.post("/standings")
def get_standings(request: StandingsRequest,service : Annotated[CompetitionInterface,Depends(get_com)]):
    return service.get_standings(request.season,request.date)