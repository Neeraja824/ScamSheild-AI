import time
import uuid
import secrets

import pytest
from fastapi import HTTPException
from cryptography.hazmat.primitives.asymmetric import rsa

from auth import verify_supabase_access_token


def test_valid_supabase_jwks_token_returns_subject(supabase_token_factory) -> None:
    user_id = str(uuid.uuid4())
    token = supabase_token_factory(user_id)

    assert verify_supabase_access_token(token) == user_id


@pytest.mark.parametrize(
    "claims_overrides",
    [
        {"iss": "https://other-project.supabase.co/auth/v1"},
        {"aud": "anon"},
        {"exp": int(time.time()) - 1},
        {"sub": "not-a-uuid"},
    ],
)
def test_invalid_supabase_claims_are_rejected(
    supabase_token_factory,
    claims_overrides: dict[str, object],
) -> None:
    token = supabase_token_factory(
        str(uuid.uuid4()),
        claims_overrides=claims_overrides,
    )

    with pytest.raises(HTTPException) as error:
        verify_supabase_access_token(token)

    assert error.value.status_code == 401


def test_token_signed_by_another_key_is_rejected(supabase_token_factory) -> None:
    different_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    token = supabase_token_factory(
        str(uuid.uuid4()),
        signing_key=different_key,
    )

    with pytest.raises(HTTPException) as error:
        verify_supabase_access_token(token)

    assert error.value.status_code == 401


def test_shared_secret_algorithm_is_rejected(supabase_token_factory) -> None:
    token = supabase_token_factory(
        str(uuid.uuid4()),
        signing_key=secrets.token_bytes(32),
        algorithm="HS256",
    )

    with pytest.raises(HTTPException) as error:
        verify_supabase_access_token(token)

    assert error.value.status_code == 401


def test_jwks_unavailable_fails_closed(monkeypatch, supabase_token_factory) -> None:
    from jwt import PyJWKClientConnectionError

    def unavailable(_url: str):
        raise PyJWKClientConnectionError("test connection failure")

    monkeypatch.setattr("auth._jwks_client", unavailable)
    token = supabase_token_factory(str(uuid.uuid4()))

    with pytest.raises(HTTPException) as error:
        verify_supabase_access_token(token)

    assert error.value.status_code == 503
