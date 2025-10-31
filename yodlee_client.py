from typing import Dict, Any, Optional
import requests
from requests.adapters import HTTPAdapter, Retry
import logging
from config import settings

logger = logging.getLogger("yodlee")

_RETRY = Retry(total=3, backoff_factor=1, status_forcelist=(429,500,502,503,504), allowed_methods=frozenset(["GET","POST"]))
_SESSION = requests.Session()
_SESSION.mount("https://", HTTPAdapter(max_retries=_RETRY))

class YodleeError(Exception):
    pass

class YodleeClient:
    def __init__(self) -> None:
        self.base = getattr(settings, "YODLEE_BASE_URL", "https://api.yodlee.com/ysl")
        self.client_id = getattr(settings, "YODLEE_CLIENT_ID", "")
        self.client_secret = getattr(settings, "YODLEE_CLIENT_SECRET", "")
        self.api_key = getattr(settings, "YODLEE_API_KEY", None)
        self.auth_path = getattr(settings, "YODLEE_AUTH_PATH", "/auth/token")
        self.accounts_path = getattr(settings, "YODLEE_ACCOUNTS_PATH", "/accounts")
        self.transactions_path = getattr(settings, "YODLEE_TRANSACTIONS_PATH", "/transactions")

    def _headers(self, token: Optional[str] = None) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if self.api_key:
            headers["Api-Key"] = self.api_key
        return headers

    def authenticate(self) -> Dict[str, Any]:
        url = f"{self.base.rstrip('/')}{self.auth_path}"
        payload = {}
        if self.client_id and self.client_secret:
            payload = {"clientId": self.client_id, "clientSecret": self.client_secret}
        elif self.api_key:
            payload = {}
        else:
            raise YodleeError("no_auth_credentials_configured")
        try:
            resp = _SESSION.post(url, json=payload, headers=self._headers(), timeout=15)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            logger.exception("Yodlee authenticate failed")
            raise YodleeError("authenticate_failed") from exc

    def get_accounts(self, access_token: str) -> Dict[str, Any]:
        url = f"{self.base.rstrip('/')}{self.accounts_path}"
        try:
            resp = _SESSION.get(url, headers=self._headers(access_token), timeout=15)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            logger.exception("Yodlee get_accounts failed")
            raise YodleeError("get_accounts_failed") from exc

    def get_transactions(self, access_token: str, account_id: Optional[str] = None, from_date: Optional[str] = None, to_date: Optional[str] = None) -> Dict[str, Any]:
        url = f"{self.base.rstrip('/')}{self.transactions_path}"
        params = {}
        if account_id:
            params["accountId"] = account_id
        if from_date:
            params["fromDate"] = from_date
        if to_date:
            params["toDate"] = to_date
        try:
            resp = _SESSION.get(url, headers=self._headers(access_token), params=params or None, timeout=20)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            logger.exception("Yodlee get_transactions failed")
            raise YodleeError("get_transactions_failed") from exc
