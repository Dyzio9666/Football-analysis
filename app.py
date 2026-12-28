from fastapi import FastAPI ,Request
from competition.competitionRouter import router
from logger import logger



app = FastAPI()
logger.info("Application started")

@app.middleware("http")
async def log_middleware(request : Request, call_next):
    log_dict = {
        "method" : request.method,
        "url" : request.url.path,
    }
    logger.info(log_dict)
    response = await call_next(request)
    return response

app.include_router(router,prefix="/api/v1/competitions")
logger.info("Routes included")