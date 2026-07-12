import inspect
from contextlib import asynccontextmanager
from typing import Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.api.dependencies import engagement_service, structured_client
from app.core.config import settings
from app.infrastructure.http.request_context import RequestContextMiddleware


@asynccontextmanager
async def lifespan(_: FastAPI):
    await engagement_service.recover()
    yield
    await engagement_service.shutdown()
    close = getattr(structured_client, "close", None)
    if close is not None:
        result = close()
        if inspect.isawaitable(result):
            await result


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
app.add_middleware(RequestContextMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/health", tags=["health"])
def health_check() -> Dict[str, str]:
    return {"status": "ok"}
