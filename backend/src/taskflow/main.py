"""TaskFlow FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from taskflow.config import get_settings
from taskflow.routers import attachments, auth, chat, security, tasks, user

settings = get_settings()

app = FastAPI(
    title="TaskFlow API",
    description="Simple Task Management API",
    version="1.0.0",
    docs_url="/api/docs" if settings.debug else None,
    redoc_url="/api/redoc" if settings.debug else None,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check() -> dict:
    """Health check endpoint for ALB."""
    return {"status": "healthy", "version": "1.0.0"}


# Include routers
app.include_router(security.router)  # Root path for .well-known verification
app.include_router(auth.router, prefix="/api/v1")
app.include_router(tasks.router, prefix="/api/v1")
app.include_router(attachments.router, prefix="/api/v1")
app.include_router(user.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
