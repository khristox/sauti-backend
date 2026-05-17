from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

class UserRole(str, Enum):
    LEARNER = "learner"
    TEACHER = "teacher"
    ADMIN = "admin"
    ORG_ADMIN = "org_admin"
    FAMILY_MANAGER = "family_manager"
    CULTURAL_CONTRIBUTOR = "cultural_contributor"

class SubscriptionTier(str, Enum):
    FREE = "free"
    BASIC = "basic"
    PRO = "pro"
    FAMILY = "family"
    ORG = "org"

class LearnerProfile(BaseModel):
    native_language: str
    target_language: str
    cefr_level: str = "A1"
    learning_goal: str
    interests: List[str] = []
    daily_practice_minutes: int = 15
    streak_days: int = 0
    total_xp: int = 0
    current_level: int = 1

class TeacherProfile(BaseModel):
    languages_taught: List[str]
    certifications: List[str] = []
    hourly_rate: float
    currency: str = "USD"
    bio: str
    intro_video_url: Optional[str] = None
    years_experience: int = 0
    rating: float = 0.0
    total_lessons: int = 0
    verification_status: str = "pending"
    background_check_completed: bool = False

class FamilyManagerProfile(BaseModel):
    child_profiles: List[Dict[str, Any]] = []
    parental_controls_enabled: bool = True
    daily_time_limit_minutes: int = 60
    approved_teachers_only: bool = True

class OrganisationProfile(BaseModel):
    organisation_name: str
    domain: str
    seats_purchased: int
    seats_used: int = 0
    sso_configured: bool = False
    cohort_ids: List[str] = []

class OnboardingRequest(BaseModel):
    email: EmailStr
    password: str
    display_name: str
    role: UserRole
    subscription_tier: SubscriptionTier = SubscriptionTier.FREE
    phone_number: Optional[str] = None
    country_code: str
    timezone: str = "Africa/Nairobi"
    
    # Role-specific profiles
    learner_profile: Optional[LearnerProfile] = None
    teacher_profile: Optional[TeacherProfile] = None
    family_profile: Optional[FamilyManagerProfile] = None
    organisation_profile: Optional[OrganisationProfile] = None

class OnboardingResponse(BaseModel):
    user_id: str
    email: str
    display_name: str
    role: UserRole
    subscription_tier: SubscriptionTier
    firestore_document_path: str
    custom_claims_set: bool
    onboarding_completed_at: datetime