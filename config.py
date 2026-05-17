import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Firebase
    FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID", "sauti-app")
    FIREBASE_PRIVATE_KEY = os.getenv("FIREBASE_PRIVATE_KEY", "").replace("\\n", "\n")
    FIREBASE_CLIENT_EMAIL = os.getenv("FIREBASE_CLIENT_EMAIL", "")
    
    # API Settings
    API_V1_PREFIX = "/api/v1"
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    # JWT Settings
    JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRATION_MINUTES = 60 * 24 * 7  # 7 days
    
    # Firestore Collections
    COLLECTION_USERS = "users"
    COLLECTION_LEARNERS = "learners"
    COLLECTION_TEACHERS = "teachers"
    COLLECTION_FAMILIES = "families"
    COLLECTION_ORGANISATIONS = "organisations"
    COLLECTION_ONBOARDING_SESSIONS = "onboarding_sessions"