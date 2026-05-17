from fastapi import APIRouter, HTTPException, status, Depends
from models.user import OnboardingRequest, OnboardingResponse
from services.onboarding_service import OnboardingService
from services.auth_service import AuthService

router = APIRouter()
onboarding_service = OnboardingService()
auth_service = AuthService()

@router.post("/onboarding/complete", response_model=OnboardingResponse, status_code=status.HTTP_201_CREATED)
async def complete_onboarding(request: OnboardingRequest):
    """
    Complete user onboarding:
    - Creates Firebase Auth user
    - Sets custom claims
    - Creates Firestore documents
    - Records onboarding session
    """
    try:
        result = onboarding_service.onboard_user(request)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/onboarding/status/{uid}")
async def get_onboarding_status(uid: str):
    """
    Check if a user has completed onboarding
    """
    result = onboarding_service.get_onboarding_status(uid)
    if not result["onboarded"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Onboarding not completed"
        )
    return result

@router.post("/onboarding/verify-email/{uid}")
async def send_verification_email(uid: str):
    """
    Send email verification link to user
    """
    user = auth_service.get_user(uid)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    link = auth_service.generate_email_verification_link(user["email"])
    if not link:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate verification link"
        )
    
    return {"message": "Verification email sent", "link": link}

@router.post("/onboarding/resend-verification/{uid}")
async def resend_verification(uid: str):
    """
    Resend email verification link
    """
    user = auth_service.get_user(uid)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user["email_verified"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already verified"
        )
    
    link = auth_service.generate_email_verification_link(user["email"])
    return {"message": "Verification email resent", "link": link}