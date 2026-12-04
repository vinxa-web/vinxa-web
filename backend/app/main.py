
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import meetings
from app.api import dashboard



app = FastAPI(
    title="Vinxa API",
    description="Backend API for Vinxa - AI Meeting Notes",
    version="1.0.0"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(
    meetings.router,
    prefix="/api/v1"
)
app.include_router(
    dashboard.router,
    prefix="/api/v1",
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
