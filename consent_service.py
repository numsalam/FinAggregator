from typing import List, Any
from datetime import datetime, timedelta

# Placeholder DB function - implement as needed
def insert_consent(user_id: str, provider: str, scopes: List[str], granted_at: datetime, expires_at: datetime) -> None:
    # persist consent into DB
    pass

def save_consent(user_id: str, provider: str, scopes: List[str], ttl_hours: int = 720) -> None:
    expires = datetime.utcnow() + timedelta(hours=ttl_hours)
    insert_consent(user_id=user_id, provider=provider, scopes=scopes, granted_at=datetime.utcnow(), expires_at=expires)
