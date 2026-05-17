from typing import Dict, Any, Optional
from datetime import datetime
from firebase_admin import auth
from firebase.admin_init import firebase_admin_instance

class AuthService:
    def __init__(self):
        self.auth = firebase_admin_instance.auth
    
    def create_user(self, email: str, password: str, display_name: str = None, phone_number: str = None) -> Dict[str, Any]:
        try:
            user = self.auth.create_user(
                email=email,
                password=password,
                display_name=display_name,
                phone_number=phone_number
            )
            return {
                "uid": user.uid,
                "email": user.email,
                "display_name": user.display_name,
                "created_at": datetime.now().isoformat()
            }
        except auth.EmailAlreadyExistsError:
            raise Exception("Email already exists")
        except Exception as e:
            raise Exception(f"User creation failed: {str(e)}")
    
    def set_custom_claims(self, uid: str, claims: Dict[str, Any]) -> bool:
        try:
            self.auth.set_custom_user_claims(uid, claims)
            return True
        except Exception as e:
            print(f"Error setting custom claims: {e}")
            return False
    
    def get_user(self, uid: str) -> Optional[Dict[str, Any]]:
        try:
            user = self.auth.get_user(uid)
            return {
                "uid": user.uid,
                "email": user.email,
                "display_name": user.display_name,
                "phone_number": user.phone_number,
                "email_verified": user.email_verified,
                "disabled": user.disabled,
                "custom_claims": user.custom_claims
            }
        except Exception as e:
            print(f"Error getting user: {e}")
            return None
    
    def verify_id_token(self, id_token: str) -> Optional[Dict[str, Any]]:
        try:
            decoded_token = self.auth.verify_id_token(id_token)
            return decoded_token
        except Exception as e:
            print(f"Error verifying token: {e}")
            return None
    
    def update_user(self, uid: str, updates: Dict[str, Any]) -> bool:
        try:
            self.auth.update_user(uid, **updates)
            return True
        except Exception as e:
            print(f"Error updating user: {e}")
            return False
    
    def delete_user(self, uid: str) -> bool:
        try:
            self.auth.delete_user(uid)
            return True
        except Exception as e:
            print(f"Error deleting user: {e}")
            return False
    
    def generate_email_verification_link(self, email: str) -> str:
        try:
            link = self.auth.generate_email_verification_link(email)
            return link
        except Exception as e:
            print(f"Error generating verification link: {e}")
            return ""
    
    def revoke_refresh_tokens(self, uid: str) -> bool:
        try:
            self.auth.revoke_refresh_tokens(uid)
            return True
        except Exception as e:
            print(f"Error revoking tokens: {e}")
            return False