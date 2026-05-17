from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from config import Config
from routers import auth, onboarding, users

app = FastAPI(
    title="SAUTI Backend API",
    description="User onboarding and management for SAUTI language learning platform",
    version="1.0.0"
)

# CORS configuration for Flutter app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://sauti.app", "https://*.sauti.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix=Config.API_V1_PREFIX, tags=["Authentication"])
app.include_router(onboarding.router, prefix=Config.API_V1_PREFIX, tags=["Onboarding"])
app.include_router(users.router, prefix=Config.API_V1_PREFIX, tags=["Users"])

@app.get("/")
async def root():
    return {"message": "SAUTI Backend API", "version": "1.0.0", "status": "operational"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=Config.DEBUG)