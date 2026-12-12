from fastapi.testclient import TestClient

import main


client = TestClient(main.app)


def test_github_pages_origin_is_allowed() -> None:
    response = client.get(
        "/health",
        headers={"Origin": "https://neeraja824.github.io"},
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "https://neeraja824.github.io"
    )


def test_github_pages_origin_can_preflight_api_post() -> None:
    response = client.options(
        "/api/analyze-message",
        headers={
            "Origin": "https://neeraja824.github.io",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "https://neeraja824.github.io"
    )
    assert "authorization" in response.headers["access-control-allow-headers"].lower()


def test_only_github_pages_origin_is_allowed() -> None:
    for origin in (
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://untrusted.example",
    ):
        response = client.get("/health", headers={"Origin": origin})

        assert response.status_code == 200
        assert "access-control-allow-origin" not in response.headers
