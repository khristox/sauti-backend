from fastapi import APIRouter, HTTPException, status, Depends
from models.requests import UpdateUserRequest
from services.auth_service import AuthService
from services.firestore_service import FirestoreService
from config import Config
from datetime import datetime

router = APIRouter()
auth_service = AuthService()
firestore_service = FirestoreService()

@router.get("/users/{uid}")
async def get_user(uid: str):
    """
    Get complete user profile from Firestore
    """
    user_doc = firestore_service.get_document(Config.COLLECTION_USERS, uid)
    if not user_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Remove sensitive fields
    user_doc.pop("device_info", None)
    
    return user_doc

@router.put("/users/{uid}")
async def update_user(uid: str, request: UpdateUserRequest):
    """
    Update user profile
    """
    # Update Firebase Auth
    auth_updates = {}
    if request.display_name:
        auth_updates["display_name"] = request.display_name
    if request.phone_number:
        auth_updates["phone_number"] = request.phone_number
    if request.photo_url:
        auth_updates["photo_url"] = request.photo_url
    
    if auth_updates:
        auth_service.update_user(uid, auth_updates)
    
    # Update Firestore
    firestore_updates = {}
    if request.display_name:
        firestore_updates["display_name"] = request.display_name
    if request.phone_number:
        firestore_updates["phone_number"] = request.phone_number
    if request.avatar_url:
        firestore_updates["avatar_url"] = request.avatar_url
    
    firestore_updates["updated_at"] = datetime.now().isoformat()
    
    if firestore_updates:
        firestore_service.update_document(
            Config.COLLECTION_USERS,
            uid,
            firestore_updates
        )
    
    # Update custom claims if subscription changed
    if request.subscription_tier:
        user = auth_service.get_user(uid)
        current_claims = user.get("custom_claims", {})
        current_claims["tier"] = request.subscription_tier
        auth_service.set_custom_claims(uid, current_claims)
    
    return {"message": "User updated successfully"}

@router.delete("/users/{uid}")
async def delete_user(uid: str):
    """
    Delete user account (soft delete)
    """
    # Soft delete - mark as disabled
    firestore_service.update_document(
        Config.COLLECTION_USERS,
        uid,
        {
            "account_disabled": True,
            "disabled_at": datetime.now().isoformat()
        }
    )
    
    # Disable in Firebase Auth
    auth_service.update_user(uid, {"disabled": True})
    
    return {"message": "User account disabled"}

@router.get("/users/{uid}/stats")
async def get_user_stats(uid: str):
    """
    Get user statistics (XP, streaks, lessons completed)
    """
    user_doc = firestore_service.get_document(Config.COLLECTION_USERS, uid)
    if not user_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "total_xp": user_doc.get("total_xp", 0),
        "current_streak": user_doc.get("current_streak", 0),
        "longest_streak": user_doc.get("longest_streak", 0),
        "total_lessons_completed": user_doc.get("total_lessons_completed", 0),
        "total_time_spent_minutes": user_doc.get("total_time_spent_minutes", 0)
    }