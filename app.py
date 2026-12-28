from fastapi import FastAPI
from competition.competitionRouter import router
from logger import logger



app = FastAPI()
logger.info("Application started")

app.include_router(router,prefix="/api/v1/competitions")
logger.info("Routes included")