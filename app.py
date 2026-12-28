from fastapi import FastAPI
from competition.competitionRouter import router



app = FastAPI()


app.include_router(router,prefix="/api/v1/competitions")


