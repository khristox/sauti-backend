from datetime import datetime
from typing import Dict, Any
from models.user import OnboardingRequest, UserRole, SubscriptionTier
from services.auth_service import AuthService
from services.firestore_service import FirestoreService
from config import Config

class OnboardingService:
    def __init__(self):
        self.auth_service = AuthService()
        self.firestore_service = FirestoreService()
    
    def onboard_user(self, request: OnboardingRequest) -> Dict[str, Any]:
        # Step 1: Create Firebase Auth user
        user_data = self.auth_service.create_user(
            email=request.email,
            password=request.password,
            display_name=request.display_name,
            phone_number=request.phone_number
        )
        
        uid = user_data["uid"]
        
        # Step 2: Prepare custom claims
        claims = self._prepare_custom_claims(request)
        self.auth_service.set_custom_claims(uid, claims)
        
        # Step 3: Prepare Firestore document
        user_document = self._prepare_user_document(request, uid)
        
        # Step 4: Write to Firestore
        self.firestore_service.create_document(
            Config.COLLECTION_USERS,
            uid,
            user_document
        )
        
        # Step 5: Create role-specific document
        self._create_role_specific_document(request, uid)
        
        # Step 6: Create onboarding session record
        self._record_onboarding_session(uid, request)
        
        return {
            "user_id": uid,
            "email": request.email,
            "display_name": request.display_name,
            "role": request.role,
            "subscription_tier": request.subscription_tier,
            "firestore_document_path": f"users/{uid}",
            "custom_claims_set": True,
            "onboarding_completed_at": datetime.now().isoformat()
        }
    
    def _prepare_custom_claims(self, request: OnboardingRequest) -> Dict[str, Any]:
        features = self._get_features_for_tier(request.subscription_tier)
        
        claims = {
            "role": request.role.value,
            "tier": request.subscription_tier.value,
            "tenant_id": "default",
            "features": features,
            "onboarded_at": datetime.now().isoformat()
        }
        
        # Add role-specific claims
        if request.role == UserRole.TEACHER:
            claims["teacher_verified"] = False
            claims["payout_method_configured"] = False
        elif request.role == UserRole.ORG_ADMIN:
            claims["org_verified"] = False
        elif request.role == UserRole.FAMILY_MANAGER:
            claims["max_children"] = 5 if request.subscription_tier == SubscriptionTier.FAMILY else 1
        
        return claims
    
    def _get_features_for_tier(self, tier: SubscriptionTier) -> list:
        feature_map = {
            SubscriptionTier.FREE: [
                "browse_catalog",
                "dictionary_lookup",
                "pronunciation_daily_10",
                "one_language"
            ],
            SubscriptionTier.BASIC: [
                "browse_catalog",
                "dictionary_lookup",
                "pronunciation_unlimited",
                "all_cefr_levels",
                "two_languages",
                "shared_teacher_chat"
            ],
            SubscriptionTier.PRO: [
                "browse_catalog",
                "dictionary_lookup",
                "pronunciation_unlimited",
                "all_cefr_levels",
                "unlimited_languages",
                "dedicated_teacher",
                "offline_mode",
                "certification_eligible",
                "translation_corner"
            ],
            SubscriptionTier.FAMILY: [
                "browse_catalog",
                "dictionary_lookup",
                "pronunciation_unlimited",
                "all_cefr_levels",
                "unlimited_languages",
                "dedicated_teacher",
                "offline_mode",
                "certification_eligible",
                "child_profiles_up_to_5",
                "parental_controls"
            ],
            SubscriptionTier.ORG: [
                "browse_catalog",
                "dictionary_lookup",
                "pronunciation_unlimited",
                "all_cefr_levels",
                "unlimited_languages",
                "dedicated_teacher_pool",
                "offline_mode",
                "certification_eligible",
                "cohort_management",
                "sso_included",
                "analytics_dashboard"
            ]
        }
        return feature_map.get(tier, feature_map[SubscriptionTier.FREE])
    
    def _prepare_user_document(self, request: OnboardingRequest, uid: str) -> Dict[str, Any]:
        base_document = {
            "uid": uid,
            "email": request.email,
            "display_name": request.display_name,
            "phone_number": request.phone_number,
            "role": request.role.value,
            "subscription_tier": request.subscription_tier.value,
            "country_code": request.country_code,
            "timezone": request.timezone,
            "email_verified": False,
            "account_disabled": False,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "last_login_at": None,
            "onboarding_completed": True,
            "onboarding_completed_at": datetime.now().isoformat(),
            
            # Profile fields
            "bio": None,
            "avatar_url": None,
            "preferences": {
                "notifications_enabled": True,
                "daily_reminder_enabled": False,
                "daily_reminder_time": "09:00",
                "sound_enabled": True,
                "language_display": request.country_code
            },
            
            # Stats
            "total_xp": 0,
            "current_streak": 0,
            "longest_streak": 0,
            "total_lessons_completed": 0,
            "total_time_spent_minutes": 0,
            
            # Metadata
            "device_info": {},
            "referral_code": None,
            "referred_by": None
        }
        
        return base_document
    
    def _create_role_specific_document(self, request: OnboardingRequest, uid: str):
        if request.role == UserRole.LEARNER and request.learner_profile:
            learner_doc = {
                "uid": uid,
                "native_language": request.learner_profile.native_language,
                "target_language": request.learner_profile.target_language,
                "cefr_level": request.learner_profile.cefr_level,
                "learning_goal": request.learner_profile.learning_goal,
                "interests": request.learner_profile.interests,
                "daily_practice_minutes": request.learner_profile.daily_practice_minutes,
                "streak_days": 0,
                "total_xp": 0,
                "current_level": 1,
                "skills": {
                    "listening": 0.0,
                    "reading": 0.0,
                    "writing": 0.0,
                    "speaking": 0.0
                },
                "modules_completed": [],
                "certifications_earned": [],
                "assigned_teacher_id": None,
                "created_at": datetime.now().isoformat()
            }
            self.firestore_service.create_document(
                Config.COLLECTION_LEARNERS,
                uid,
                learner_doc
            )
        
        elif request.role == UserRole.TEACHER and request.teacher_profile:
            teacher_doc = {
                "uid": uid,
                "languages_taught": request.teacher_profile.languages_taught,
                "certifications": request.teacher_profile.certifications,
                "hourly_rate": request.teacher_profile.hourly_rate,
                "currency": request.teacher_profile.currency,
                "bio": request.teacher_profile.bio,
                "intro_video_url": request.teacher_profile.intro_video_url,
                "years_experience": request.teacher_profile.years_experience,
                "rating": 0.0,
                "total_lessons": 0,
                "total_students": 0,
                "verification_status": "pending",
                "background_check_completed": False,
                "payout_method_configured": False,
                "availability_calendar": {},
                "reviews": [],
                "earnings_total": 0.0,
                "earnings_pending": 0.0,
                "created_at": datetime.now().isoformat()
            }
            self.firestore_service.create_document(
                Config.COLLECTION_TEACHERS,
                uid,
                teacher_doc
            )
        
        elif request.role == UserRole.FAMILY_MANAGER and request.family_profile:
            family_doc = {
                "uid": uid,
                "child_profiles": request.family_profile.child_profiles,
                "parental_controls_enabled": request.family_profile.parental_controls_enabled,
                "daily_time_limit_minutes": request.family_profile.daily_time_limit_minutes,
                "approved_teachers_only": request.family_profile.approved_teachers_only,
                "approved_teacher_ids": [],
                "subscription_pool": {
                    "max_seats": 5 if request.subscription_tier == SubscriptionTier.FAMILY else 1,
                    "used_seats": 0
                },
                "created_at": datetime.now().isoformat()
            }
            self.firestore_service.create_document(
                Config.COLLECTION_FAMILIES,
                uid,
                family_doc
            )
        
        elif request.role == UserRole.ORG_ADMIN and request.organisation_profile:
            org_doc = {
                "uid": uid,
                "organisation_name": request.organisation_profile.organisation_name,
                "domain": request.organisation_profile.domain,
                "seats_purchased": request.organisation_profile.seats_purchased,
                "seats_used": 0,
                "sso_configured": False,
                "cohort_ids": [],
                "learners": [],
                "teachers": [],
                "billing_cycle": "monthly",
                "payment_method_configured": False,
                "created_at": datetime.now().isoformat()
            }
            self.firestore_service.create_document(
                Config.COLLECTION_ORGANISATIONS,
                uid,
                org_doc
            )
    
    def _record_onboarding_session(self, uid: str, request: OnboardingRequest):
        session_data = {
            "uid": uid,
            "email": request.email,
            "role": request.role.value,
            "subscription_tier": request.subscription_tier.value,
            "country_code": request.country_code,
            "onboarded_at": datetime.now().isoformat(),
            "ip_address": None,
            "user_agent": None
        }
        self.firestore_service.create_document(
            Config.COLLECTION_ONBOARDING_SESSIONS,
            uid,
            session_data
        )
    
    def get_onboarding_status(self, uid: str) -> Dict[str, Any]:
        user_doc = self.firestore_service.get_document(Config.COLLECTION_USERS, uid)
        if not user_doc:
            return {"onboarded": False, "message": "User not found"}
        
        return {
            "onboarded": user_doc.get("onboarding_completed", False),
            "onboarded_at": user_doc.get("onboarding_completed_at"),
            "role": user_doc.get("role"),
            "subscription_tier": user_doc.get("subscription_tier")
        }