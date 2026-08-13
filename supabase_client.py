import os
import requests
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

REST_URL = f"{SUPABASE_URL}/rest/v1/orders"


class SupabaseError(Exception):
    def __init__(self, message, status_code=None, code=None, details=None):
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.details = details


def _headers():
    return {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    }


def _raise_for_supabase(response):
    if response.status_code >= 400:
        try:
            body = response.json()
        except ValueError:
            body = {}
        message = body.get("message") or response.reason or "Unknown error"
        raise SupabaseError(
            message=message,
            status_code=response.status_code,
            code=body.get("code"),
            details=body.get("details"),
        )


def table_ready():
    try:
        response = requests.get(
            REST_URL, headers=_headers(), params={"select": "*", "limit": "1"}, timeout=10
        )
        return response.status_code != 404
    except requests.RequestException:
        return False


def get_orders():
    try:
        response = requests.get(
            REST_URL,
            headers=_headers(),
            params={"select": "*", "order": "created_at.desc"},
            timeout=10,
        )
        if response.status_code == 404:
            return []
        _raise_for_supabase(response)
        return response.json()
    except (requests.RequestException, SupabaseError):
        return []


def create_order(order):
    response = requests.post(REST_URL, headers=_headers(), json=order, timeout=10)
    _raise_for_supabase(response)
    return response.json()