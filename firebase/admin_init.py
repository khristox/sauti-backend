import firebase_admin
from firebase_admin import credentials, auth, firestore
from config import Config

class FirebaseAdmin:
    _instance = None
    _db = None
    _auth = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        if not firebase_admin._apps:
            cred = credentials.Certificate({
                "type": "service_account",
                "project_id": Config.FIREBASE_PROJECT_ID,
                "private_key_id": "auto-generated",
                "private_key": Config.FIREBASE_PRIVATE_KEY,
                "client_email": Config.FIREBASE_CLIENT_EMAIL,
                "client_id": "",
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                "client_x509_cert_url": f"https://www.googleapis.com/robot/v1/metadata/x509/{Config.FIREBASE_CLIENT_EMAIL}"
            })
            firebase_admin.initialize_app(cred)
        
        self._db = firestore.client()
        self._auth = auth
    
    @property
    def db(self):
        return self._db
    
    @property
    def auth(self):
        return self._auth

# Singleton instance
firebase_admin_instance = FirebaseAdmin()