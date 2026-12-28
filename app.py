from fastapi import FastAPI ,Request
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from competition.competitionRouter import router
from logger import logger
from rate_limiter import limiter


app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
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
