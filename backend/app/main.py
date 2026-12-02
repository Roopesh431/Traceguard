
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.routes import router
from app.api.upload import router as upload_router
from app.api.similarity import router as similarity_router
from app.api.image_comparison import router as image_comparison_router


# Initialize FastAPI first
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Digital Content Forensics and Origin Investigation Platform"
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


# Register API routers only after app initialization
app.include_router(router, prefix=settings.API_PREFIX)
app.include_router(upload_router, prefix=settings.API_PREFIX)
app.include_router(similarity_router, prefix=settings.API_PREFIX)
app.include_router(image_comparison_router,prefix=settings.API_PREFIX)


@app.get("/")
def root():
    return {
        "message": "Welcome to TRACEGUARD",
        "status": "online"
    }
