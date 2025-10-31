from typing import Dict, Any, Optional
import requests
from requests.adapters import HTTPAdapter, Retry
import logging
from urllib.parse import urlencode
from config import settings

logger = logging.getLogger("truelayer")

_RETRY = Retry(total=3, backoff_factor=1, status_forcelist=(429,500,502,503,504), allowed_methods=frozenset(["GET","POST"]))
_SESSION = requests.Session()
_SESSION.mount("https://", HTTPAdapter(max_retries=_RETRY))

class TrueLayerError(Exception):
    pass

class TrueLayerClient:
    def __init__(self) -> None:
        self.client_id = settings.TRUELAYER_CLIENT_ID
        self.client_secret = settings.TRUELAYER_CLIENT_SECRET
        self.redirect_uri = settings.TRUELAYER_REDIRECT_URI
        self.base_auth = getattr(settings, "TRUELAYER_BASE_AUTH_URL", "https://auth.truelayer.com")
        self.base_api = getattr(settings, "TRUELAYER_BASE_API_URL", "https://api.truelayer.com")
        self.default_scopes = ["accounts", "transactions"]

    def build_authorize_url(self, state: str, scopes: Optional[list] = None, optional_params: Optional[Dict[str,str]] = None) -> str:
        scopes = scopes or self.default_scopes
        params = {
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": " ".join(scopes),
            "state": state,
        }
        if optional_params:
            params.update(optional_params)
        url = f"{self.base_auth.rstrip('/')}/?{urlencode(params)}"
        return url

    def exchange_code_for_token(self, code: str) -> Dict[str, Any]:
        token_url = f"{self.base_auth.rstrip('/')}/connect/token"
        payload = {
            "grant_type": "authorization_code",
            "code": code,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "redirect_uri": self.redirect_uri,
        }
        try:
            resp = _SESSION.post(token_url, data=payload, timeout=15)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            logger.exception("TrueLayer token exchange failed")
            raise TrueLayerError("token_exchange_failed") from exc

    def refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        token_url = f"{self.base_auth.rstrip('/')}/connect/token"
        payload = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }
        try:
            resp = _SESSION.post(token_url, data=payload, timeout=15)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            logger.exception("TrueLayer refresh token failed")
            raise TrueLayerError("refresh_failed") from exc

    def _auth_headers(self, access_token: str) -> Dict[str, str]:
        return {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}

    def get_accounts(self, access_token: str) -> Dict[str, Any]:
        accounts_path = getattr(settings, "TRUELAYER_ACCOUNTS_PATH", "/data/v1/accounts")
        url = f"{self.base_api.rstrip('/')}{accounts_path}"
        try:
            resp = _SESSION.get(url, headers=self._auth_headers(access_token), timeout=15)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            logger.exception("TrueLayer get_accounts failed")
            raise TrueLayerError("get_accounts_failed") from exc

    def get_transactions(self, access_token: str, account_id: Optional[str] = None, from_date: Optional[str] = None, to_date: Optional[str] = None) -> Dict[str, Any]:
        base_path = getattr(settings, "TRUELAYER_TRANSACTIONS_PATH", "/data/v1/transactions")
        url = f"{self.base_api.rstrip('/')}{base_path}"
        params = {}
        if account_id:
            params["account_id"] = account_id
        if from_date:
            params["from"] = from_date
        if to_date:
            params["to"] = to_date
        try:
            resp = _SESSION.get(url, headers=self._auth_headers(access_token), params=params or None, timeout=20)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            logger.exception("TrueLayer get_transactions failed")
            raise TrueLayerError("get_transactions_failed") from exc
