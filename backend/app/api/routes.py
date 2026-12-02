
from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "TRACEGUARD",
        "message": "Backend is running successfully"
    }


@router.get("/info")
def application_info():
    return {
        "name": "TRACEGUARD",
        "purpose": "Digital Content Forensics",
        "version": "1.0.0"
    }
    