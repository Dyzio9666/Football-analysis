from fastapi import APIRouter
from  typing import  Annotated

from fastapi.params import Depends

from competition.competitionInterface import CompetitionInterface
from competition.competitionService import get_competition_service as get_com
router = APIRouter()

@router.get("/")
def get_teams(service : Annotated[CompetitionInterface,Depends(get_com)]):
    return service.get_all_teams()
