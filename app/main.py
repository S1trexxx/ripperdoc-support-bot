import logging
import time
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.routers import auth_router, chat_router

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("ripperdoc_bot")

app = FastAPI(
    title="RipperDoc OS — Чат-бот техподдержки имплантов",
    description="Итоговый проект по курсу 'Разработка программных модулей. Продвинутый Python'",
    version="1.0.0"
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    try:
        response = await call_next(request)
        duration = round((time.time() - start_time) * 1000, 2)
        logger.info(f"{request.method} {request.url.path} -> {response.status_code} ({duration} ms)")
        return response
    except Exception as exc:
        logger.error(f"Необработанная ошибка при {request.method} {request.url.path}: {exc}")
        return JSONResponse(status_code=500, content={"detail": "Внутренний сбой сервера"})

app.include_router(auth_router.router)
app.include_router(chat_router.router)
