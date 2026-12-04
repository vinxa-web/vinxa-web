
from fastapi import FastAPI

app = FastAPI(
    title="Vinxa API",
    description="Backend API for Vinxa - AI-powered meeting notes",
    version="1.0.0"
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to Vinxa API",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "vinxa-backend"
    }
