from fastapi import FastAPI, HTTPException, Request, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Any, Dict, List
import logging
from config import settings
from truelayer_client import TrueLayerClient
from yodlee_client import YodleeClient
from consent_service import save_consent
from secure_store import encrypt_token
import base64, os

logger = logging.getLogger("app")

app = FastAPI(title="Fin Aggregator Demo")

class LinkRequest(BaseModel):
    user_id: str
    provider: str

class ExchangeRequest(BaseModel):
    user_id: str
    provider: str
    code: str

@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok"}

@app.post("/link")
async def link(req: LinkRequest) -> Dict[str, Any]:
    if req.provider == "truelayer":
        client = TrueLayerClient()
        url = client.build_authorize_url(state=req.user_id)
        return {"auth_url": url}
    elif req.provider == "yodlee":
        # Yodlee typically uses FastLink or a different flow; for demo return instructions
        return {"message": "Redirect user to Yodlee FastLink per provider docs"}
    else:
        raise HTTPException(status_code=400, detail="unsupported provider")

@app.post("/exchange")
async def exchange(req: ExchangeRequest, background: BackgroundTasks) -> Dict[str, Any]:
    # NOTE: This demo stores tokens encrypted with an in-memory master key derived for illustration.
    # In production, use Vault/KMS to provide a secure master key.
    master_key = base64.b64decode(os.getenv("DEV_MASTER_KEY_B64", base64.b64encode(os.urandom(32)).decode()))
    if req.provider == "truelayer":
        client = TrueLayerClient()
        try:
            tokens = client.exchange_code_for_token(req.code)
        except Exception:
            raise HTTPException(status_code=400, detail="token exchange failed")
        access_token = tokens.get("access_token")
        refresh_token = tokens.get("refresh_token")
        nonce_at, cipher_at = encrypt_token(master_key, access_token)
        # persist tokens to DB (placeholder) - for demo we return the encrypted blobs
        save_consent(req.user_id, "truelayer", ["accounts", "transactions"])
        return {"access_token_nonce": nonce_at, "access_token_ciphertext": cipher_at}
    elif req.provider == "yodlee":
        client = YodleeClient()
        # Yodlee usually has different flows; for demo authenticate server-side
        auth = client.authenticate()
        access_token = auth.get("accessToken") or auth.get("token")
        if not access_token:
            raise HTTPException(status_code=400, detail="yodlee auth failed")
        nonce_at, cipher_at = encrypt_token(master_key, access_token)
        save_consent(req.user_id, "yodlee", ["accounts", "transactions"])
        return {"access_token_nonce": nonce_at, "access_token_ciphertext": cipher_at}
    else:
        raise HTTPException(status_code=400, detail="unsupported provider")
