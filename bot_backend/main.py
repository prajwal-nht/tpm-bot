"""
TPM Estimator GitHub Bot - Main Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from config import Config
from routers import webhooks, api

# Validate configuration
Config.validate()

# Initialize FastAPI app
app = FastAPI(
    title="TPM Estimator Bot",
    description="AI-powered GitHub bot for work estimation",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])
app.include_router(api.router, prefix="/api", tags=["api"])

@app.get("/")
async def root():
    return {
        "name": "TPM Estimator Bot",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
