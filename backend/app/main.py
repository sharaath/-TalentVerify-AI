from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import resume, session, interview, summary

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered role-based candidate screening system API",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# CORS configuration
# Allow requests from React frontend (typically http://localhost:5173 or similar dev servers)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(resume.router, prefix="/api")
app.include_router(session.router, prefix="/api")
app.include_router(interview.router, prefix="/api")
app.include_router(summary.router, prefix="/api")

@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "debug_mode": settings.DEBUG,
        "chroma_dir": settings.CHROMA_PERSIST_DIR
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
