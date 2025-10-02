import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel

from cruds.users import add_admin_user
from database import sessionmanager
from routers.auth import router as auth_router
from routers.health import router as health_router
from routers.users import router as users_router
from settings.config import settings

logging.basicConfig(
    stream=sys.stdout,
    level=logging.DEBUG if settings.LOG_LEVEL == "DEBUG" else logging.INFO,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    import models  # noqa: F401

    # Setup
    async with sessionmanager._engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    # Add admin user
    async with sessionmanager.session() as db_session:
        await add_admin_user(db_session)

    yield
    # Shutdown
    if sessionmanager._engine is not None:
        # Close the DB connection
        await sessionmanager.close()


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="A FastAPI application using uv as package manager",
    version="0.1.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_CREDENTIALS,
    allow_methods=settings.CORS_METHODS,
    allow_headers=settings.CORS_HEADERS,
)

# Include routers
app.include_router(users_router)
app.include_router(health_router)
app.include_router(auth_router)


@app.get("/")
async def root():
    return {"message": "Welcome to FastAPI application - Updated by professor test"}
