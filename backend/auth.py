"""Authentication helpers for Supabase-issued access tokens."""

from __future__ import annotations

import logging
import os
import uuid
from functools import lru_cache
from urllib.parse import urlsplit

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient, PyJWKClientConnectionError, PyJWKClientError

logger = logging.getLogger(__name__)

_ALLOWED_ALGORITHMS = ("ES256", "RS256")
_AUTHENTICATED_AUDIENCE = "authenticated"
_bearer_scheme = HTTPBearer(auto_error=False)


def _supabase_issuer() -> str:
    project_url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    parsed_url = urlsplit(project_url)
    if (
        parsed_url.scheme != "https"
        or not parsed_url.netloc
        or parsed_url.path not in ("", "/")
        or parsed_url.query
        or parsed_url.fragment
    ):
        raise HTTPException(
            status_code=503,
            detail="Supabase authentication is not configured correctly.",
        )
    return f"{project_url}/auth/v1"


@lru_cache(maxsize=4)
def _jwks_client(jwks_url: str) -> PyJWKClient:
    return PyJWKClient(jwks_url, cache_jwk_set=True, lifespan=300, timeout=5)


def verify_supabase_access_token(access_token: str) -> str:
    issuer = _supabase_issuer()
    jwks_url = f"{issuer}/.well-known/jwks.json"

    try:
        header = jwt.get_unverified_header(access_token)
        if header.get("alg") not in _ALLOWED_ALGORITHMS:
            raise jwt.InvalidAlgorithmError("Unsupported Supabase signing algorithm.")
        signing_key = _jwks_client(jwks_url).get_signing_key_from_jwt(access_token)
        claims = jwt.decode(
            access_token,
            signing_key.key,
            algorithms=list(_ALLOWED_ALGORITHMS),
            audience=_AUTHENTICATED_AUDIENCE,
            issuer=issuer,
            options={"require": ["aud", "exp", "iss", "sub"]},
        )
        return str(uuid.UUID(claims["sub"]))
    except PyJWKClientConnectionError as error:
        logger.exception("Could not retrieve Supabase signing keys.")
        raise HTTPException(
            status_code=503,
            detail="Supabase authentication is temporarily unavailable.",
        ) from error
    except (jwt.InvalidTokenError, PyJWKClientError, KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None


def optional_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
) -> str | None:
    if credentials is None:
        return None
    return verify_supabase_access_token(credentials.credentials)


def require_user_id(user_id: str | None = Depends(optional_user_id)) -> str:
    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication is required to access scan history.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user_id
