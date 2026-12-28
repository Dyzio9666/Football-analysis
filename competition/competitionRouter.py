import datetime

from fastapi import APIRouter, Request
from  typing import  Annotated

from fastapi.params import Depends
from pydantic import BaseModel, PastDate

from competition.competitionInterface import CompetitionInterface
from competition.competitionService import get_competition_service as get_com
from rate_limiter import limiter
router = APIRouter()


class StandingsRequest(BaseModel):
    #  year
    season: int
    # data of the standings
    date : PastDate
@router.get("/")
@limiter.limit("1/5minutes")
def get_teams(request: Request, service : Annotated[CompetitionInterface,Depends(get_com)]):
    return service.get_all_teams()
@router.post("/standings")
@limiter.limit("1/5minutes")
def get_standings(request: Request, payload: StandingsRequest, service : Annotated[CompetitionInterface,Depends(get_com)]):
    return service.get_standings(payload.season,payload.date)
