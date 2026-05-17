from typing import Dict, Any, Optional, List
from google.cloud.firestore import ArrayUnion, ArrayRemove
from firebase.admin_init import firebase_admin_instance

class FirestoreService:
    def __init__(self):
        self.db = firebase_admin_instance.db
    
    def create_document(self, collection: str, document_id: str, data: Dict[str, Any]) -> bool:
        try:
            doc_ref = self.db.collection(collection).document(document_id)
            doc_ref.set(data)
            return True
        except Exception as e:
            print(f"Error creating document: {e}")
            return False
    
    def get_document(self, collection: str, document_id: str) -> Optional[Dict[str, Any]]:
        try:
            doc_ref = self.db.collection(collection).document(document_id)
            doc = doc_ref.get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            print(f"Error getting document: {e}")
            return None
    
    def update_document(self, collection: str, document_id: str, updates: Dict[str, Any]) -> bool:
        try:
            doc_ref = self.db.collection(collection).document(document_id)
            doc_ref.update(updates)
            return True
        except Exception as e:
            print(f"Error updating document: {e}")
            return False
    
    def delete_document(self, collection: str, document_id: str) -> bool:
        try:
            doc_ref = self.db.collection(collection).document(document_id)
            doc_ref.delete()
            return True
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False
    
    def query_documents(self, collection: str, field: str, operator: str, value: Any) -> List[Dict[str, Any]]:
        try:
            docs = self.db.collection(collection).where(field, operator, value).stream()
            return [doc.to_dict() for doc in docs]
        except Exception as e:
            print(f"Error querying documents: {e}")
            return []
    
    def add_to_array(self, collection: str, document_id: str, array_field: str, value: Any) -> bool:
        try:
            doc_ref = self.db.collection(collection).document(document_id)
            doc_ref.update({array_field: ArrayUnion([value])})
            return True
        except Exception as e:
            print(f"Error adding to array: {e}")
            return False
    
    def remove_from_array(self, collection: str, document_id: str, array_field: str, value: Any) -> bool:
        try:
            doc_ref = self.db.collection(collection).document(document_id)
            doc_ref.update({array_field: ArrayRemove([value])})
            return True
        except Exception as e:
            print(f"Error removing from array: {e}")
            return False