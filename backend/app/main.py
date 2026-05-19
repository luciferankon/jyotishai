"""JyotishAI — FastAPI application entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routers import astrology, horoscope, panchang, compatibility, chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: initialize Swiss Ephemeris path
    import swisseph as swe
    swe.set_ephe_path(None)  # Use built-in ephemeris
    yield
    # Shutdown
    swe.close()


settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="India's first free AI-powered Vedic astrology platform",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "version": settings.APP_VERSION}


# Register routers
app.include_router(astrology.router, prefix=f"{settings.API_PREFIX}/astrology", tags=["Astrology"])
app.include_router(horoscope.router, prefix=f"{settings.API_PREFIX}/horoscope", tags=["Horoscope"])
app.include_router(panchang.router, prefix=f"{settings.API_PREFIX}/panchang", tags=["Panchang"])
app.include_router(
    compatibility.router, prefix=f"{settings.API_PREFIX}/compatibility", tags=["Compatibility"]
)
app.include_router(chat.router, prefix=f"{settings.API_PREFIX}/chat", tags=["Chat"])
