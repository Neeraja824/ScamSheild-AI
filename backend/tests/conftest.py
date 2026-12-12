import time
import secrets
from types import SimpleNamespace
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

import auth

SUPABASE_URL = "https://scamshield-test.supabase.co"


@pytest.fixture
def supabase_token_factory(monkeypatch):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()

    class TestJwksClient:
        def get_signing_key_from_jwt(self, _token: str) -> SimpleNamespace:
            return SimpleNamespace(key=public_key)

    monkeypatch.setenv("SUPABASE_URL", SUPABASE_URL)
    monkeypatch.setattr(auth, "_jwks_client", lambda _url: TestJwksClient())

    def create_token(
        user_id: str,
        *,
        claims_overrides: dict[str, Any] | None = None,
        signing_key: Any | None = None,
        algorithm: str = "RS256",
    ) -> str:
        now = int(time.time())
        claims: dict[str, Any] = {
            "iss": f"{SUPABASE_URL}/auth/v1",
            "aud": "authenticated",
            "sub": user_id,
            "iat": now,
            "exp": now + 300,
        }
        claims.update(claims_overrides or {})
        return jwt.encode(
            claims,
            signing_key or private_key,
            algorithm=algorithm,
            headers={"kid": "test-key"},
        )

    return create_token
