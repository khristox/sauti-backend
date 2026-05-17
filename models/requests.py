from pydantic import BaseModel
from typing import Optional, Dict, Any

class FirebaseTokenRequest(BaseModel):
    id_token: str

class UpdateUserRequest(BaseModel):
    display_name: Optional[str] = None
    phone_number: Optional[str] = None
    photo_url: Optional[str] = None
    subscription_tier: Optional[str] = None
    custom_claims: Optional[Dict[str, Any]] = None

class VerifyEmailRequest(BaseModel):
    email: str
    verification_code: str