from typing import Any
from secure_store import decrypt_token, encrypt_token
from truelayer_client import TrueLayerClient
from yodlee_client import YodleeClient
import logging
from datetime import datetime

logger = logging.getLogger("refresh")

# Placeholder DB functions - replace with real DB access in your app
def get_tokens_to_refresh() -> list:
    # should return records with fields: id, provider, nonce, ciphertext
    return []

def save_refreshed_token(record_id: Any, nonce: str, ciphertext: str, updated_at: datetime) -> None:
    # persist the refreshed token (encrypted) into DB
    pass

def refresh_all_tokens(master_key: bytes) -> None:
    for record in get_tokens_to_refresh():
        try:
            if record["provider"] == "truelayer":
                client = TrueLayerClient()
                access_token = decrypt_token(master_key, record["nonce"], record["ciphertext"])
                refreshed = client.refresh_token(access_token)
            elif record["provider"] == "yodlee":
                client = YodleeClient()
                access_token = decrypt_token(master_key, record["nonce"], record["ciphertext"])
                # Yodlee flows vary; authenticate() may be used
                refreshed = client.authenticate()
            else:
                logger.warning("unknown provider %s", record["provider"])
                continue

            new_token = refreshed.get("access_token") or refreshed.get("token")
            if not new_token:
                logger.warning("no token in refresh response for record %s", record.get("id"))
                continue
            nonce, ciphertext = encrypt_token(master_key, new_token)
            save_refreshed_token(record.get("id"), nonce, ciphertext, datetime.utcnow())
        except Exception:
            logger.exception("refresh failed for record %s", record.get("id"))
