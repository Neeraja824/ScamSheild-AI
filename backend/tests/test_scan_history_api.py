import json
import sqlite3
import uuid

import pytest
from fastapi.testclient import TestClient

import main
import scan_history

USER_A = "11111111-1111-4111-8111-111111111111"
USER_B = "22222222-2222-4222-8222-222222222222"


@pytest.fixture
def client(tmp_path, monkeypatch, supabase_token_factory) -> TestClient:
    database_path = tmp_path / "scan-history.sqlite3"
    monkeypatch.setenv("SCAMSHIELD_HISTORY_DB_PATH", str(database_path))
    scan_history.initialize_database()
    headers = {"Authorization": f"Bearer {supabase_token_factory(USER_A)}"}
    with TestClient(main.app, headers=headers) as test_client:
        yield test_client


@pytest.fixture
def anonymous_client(client) -> TestClient:
    with TestClient(main.app) as test_client:
        yield test_client


@pytest.fixture
def user_client_factory(supabase_token_factory):
    def create_client(user_id: str) -> TestClient:
        token = supabase_token_factory(user_id)
        return TestClient(
            main.app,
            headers={"Authorization": f"Bearer {token}"},
        )

    return create_client


def _mock_prediction(monkeypatch, label: str = "spam") -> None:
    monkeypatch.setattr(
        main,
        "predict_message",
        lambda _message: {
            "predicted_label": label,
            "model_probability": 0.91,
        },
    )


def test_message_url_and_screenshot_scans_are_recorded_without_input_text(
    client: TestClient,
    monkeypatch,
) -> None:
    _mock_prediction(monkeypatch)
    message = "private message text unique-marker-129"
    screenshot_text = "private OCR text unique-marker-832"
    submitted_url = "https://private.example/path?token=unique-marker-773"

    message_response = client.post("/api/analyze-message", json={"message": message})
    url_response = client.post("/api/analyze-url", json={"url": submitted_url})
    screenshot_response = client.post(
        "/api/analyze-screenshot",
        json={"extracted_text": screenshot_text},
    )

    assert message_response.status_code == 200
    assert set(message_response.json()) == {
        "predicted_label",
        "risk_level",
        "model_probability",
        "explanation",
        "warning_signs",
        "recommendations",
    }
    assert url_response.status_code == 200
    assert set(url_response.json()) == {
        "risk_level",
        "risk_indicators",
        "explanation",
        "warning_signs",
        "recommendations",
    }
    assert screenshot_response.status_code == 200
    assert screenshot_response.json() == message_response.json()

    history = client.get("/api/scan-history").json()
    assert history["total"] == 3
    assert {item["scan_type"] for item in history["items"]} == {
        "message",
        "url",
        "screenshot",
    }
    history_text = json.dumps(history)
    assert message not in history_text
    assert submitted_url not in history_text
    assert screenshot_text not in history_text

    details_by_type = {
        item["scan_type"]: client.get(
            f"/api/scan-history/{item['scan_id']}"
        ).json()
        for item in history["items"]
    }
    assert details_by_type["message"]["predicted_class"] == "spam"
    assert details_by_type["message"]["model_confidence"] == 0.91
    assert message not in json.dumps(details_by_type["message"])
    assert submitted_url not in json.dumps(details_by_type["url"])
    assert screenshot_text not in json.dumps(details_by_type["screenshot"])
    assert "character_count" in details_by_type["screenshot"]["details"]


def test_history_pagination_and_scan_type_filtering(client: TestClient, monkeypatch) -> None:
    _mock_prediction(monkeypatch, "legitimate")
    client.post("/api/analyze-message", json={"message": "first"})
    client.post("/api/analyze-url", json={"url": "https://one.example"})
    client.post("/api/analyze-screenshot", json={"extracted_text": "third"})

    first_page = client.get("/api/scan-history?limit=1&offset=0").json()
    second_page = client.get("/api/scan-history?limit=1&offset=1").json()
    messages = client.get("/api/scan-history?scan_type=message").json()
    screenshots = client.get("/api/scan-history?scan_type=screenshot").json()

    assert first_page["total"] == 3
    assert len(first_page["items"]) == 1
    assert len(second_page["items"]) == 1
    assert first_page["items"][0]["scan_id"] != second_page["items"][0]["scan_id"]
    assert messages["total"] == 1
    assert messages["items"][0]["scan_type"] == "message"
    assert screenshots["total"] == 1
    assert screenshots["items"][0]["scan_type"] == "screenshot"


def test_unknown_scan_id_returns_404(client: TestClient) -> None:
    response = client.get("/api/scan-history/not-a-scan-id")

    assert response.status_code == 404
    assert response.json()["detail"] == "Scan history record not found."


def test_clearing_history_returns_deleted_count_and_clears_dashboard(
    client: TestClient,
    monkeypatch,
) -> None:
    _mock_prediction(monkeypatch)
    client.post("/api/analyze-message", json={"message": "one"})
    client.post("/api/analyze-url", json={"url": "https://example.com"})

    response = client.delete("/api/scan-history")

    assert response.status_code == 200
    assert response.json() == {"deleted_count": 2}
    assert client.get("/api/scan-history").json()["total"] == 0
    assert client.get("/api/dashboard/summary").json()["total_scans"] == 0


def test_dashboard_summary_reports_counts_and_recent_scans(
    client: TestClient,
    monkeypatch,
) -> None:
    _mock_prediction(monkeypatch)
    client.post("/api/analyze-message", json={"message": "message"})
    client.post("/api/analyze-url", json={"url": "https://example.com"})
    client.post("/api/analyze-screenshot", json={"extracted_text": "screenshot"})

    response = client.get("/api/dashboard/summary")

    assert response.status_code == 200
    summary = response.json()
    assert summary["total_scans"] == 3
    assert summary["scan_type_counts"] == {
        "message": 1,
        "url": 1,
        "screenshot": 1,
    }
    assert sum(summary["risk_level_counts"].values()) == 3
    assert summary["latest_scan_at"].endswith("Z")
    assert len(summary["recent_scans"]) == 3


def test_database_records_persist_across_connections(client: TestClient) -> None:
    inserted = scan_history.insert_scan(
        owner_id=USER_A,
        scan_type="message",
        risk_level="unconfirmed",
        predicted_class="legitimate",
        model_confidence=0.73,
        warning_signs=[],
        recommendations=["Verify independently."],
        explanation="The classification is not proof of safety.",
        details={"character_count": 22},
    )

    retrieved = scan_history.get_scan(USER_A, inserted["scan_id"])
    assert retrieved == inserted
    assert retrieved["timestamp"].endswith("Z")


def test_history_filter_and_pagination_validation(client: TestClient) -> None:
    assert client.get("/api/scan-history?scan_type=unknown").status_code == 422
    assert client.get("/api/scan-history?limit=101").status_code == 422
    assert client.get("/api/scan-history?offset=-1").status_code == 422


def test_each_scan_record_gets_a_unique_id(client: TestClient) -> None:
    first = scan_history.insert_scan(
        owner_id=USER_A,
        scan_type="url",
        risk_level="unverified",
        explanation="No checked patterns found; the URL remains unverified.",
        warning_signs=[],
        recommendations=[],
    )
    second = scan_history.insert_scan(
        owner_id=USER_A,
        scan_type="url",
        risk_level="unverified",
        explanation="No checked patterns found; the URL remains unverified.",
        warning_signs=[],
        recommendations=[],
    )

    assert first["scan_id"] != second["scan_id"]


def test_anonymous_analyses_work_without_saving_history(
    anonymous_client: TestClient,
    client: TestClient,
    monkeypatch,
) -> None:
    _mock_prediction(monkeypatch)

    message_response = anonymous_client.post(
        "/api/analyze-message",
        json={"message": "A message that should not be retained."},
    )
    screenshot_response = anonymous_client.post(
        "/api/analyze-screenshot",
        json={"extracted_text": "Anonymous OCR text."},
    )
    url_response = anonymous_client.post(
        "/api/analyze-url",
        json={"url": "https://anonymous.example"},
    )

    assert message_response.status_code == 200
    assert screenshot_response.status_code == 200
    assert url_response.status_code == 200
    assert client.get("/api/scan-history").json()["total"] == 0


def test_history_routes_require_authentication_and_cannot_be_cleared_anonymously(
    client: TestClient,
    anonymous_client: TestClient,
    monkeypatch,
) -> None:
    _mock_prediction(monkeypatch)
    client.post("/api/analyze-message", json={"message": "A saved user scan."})
    scan_id = client.get("/api/scan-history").json()["items"][0]["scan_id"]

    assert anonymous_client.get("/api/scan-history").status_code == 401
    assert anonymous_client.get(f"/api/scan-history/{scan_id}").status_code == 401
    assert anonymous_client.get("/api/dashboard/summary").status_code == 401
    assert anonymous_client.delete("/api/scan-history").status_code == 401
    assert client.get("/api/scan-history").json()["total"] == 1


def test_users_can_only_read_and_delete_their_own_history(
    client: TestClient,
    user_client_factory,
    monkeypatch,
) -> None:
    _mock_prediction(monkeypatch)
    client.post("/api/analyze-message", json={"message": "User A scan."})
    user_a_scan_id = client.get("/api/scan-history").json()["items"][0]["scan_id"]

    with user_client_factory(USER_B) as user_b:
        user_b.post("/api/analyze-url", json={"url": "https://user-b.example"})

        user_b_history = user_b.get("/api/scan-history").json()
        assert user_b_history["total"] == 1
        user_b_scan_id = user_b_history["items"][0]["scan_id"]
        assert user_b.get(f"/api/scan-history/{user_a_scan_id}").status_code == 404
        assert user_b.get("/api/dashboard/summary").json()["total_scans"] == 1
        assert user_b.delete("/api/scan-history").json()["deleted_count"] == 1
        assert user_b.get("/api/scan-history").json()["total"] == 0
        assert user_b.get(f"/api/scan-history/{user_b_scan_id}").status_code == 404

    assert client.get("/api/scan-history").json()["total"] == 1
    assert client.get(f"/api/scan-history/{user_a_scan_id}").status_code == 200


def test_legacy_rows_remain_unassigned_and_inaccessible(
    tmp_path,
    monkeypatch,
    supabase_token_factory,
) -> None:
    legacy_scan_id = str(uuid.uuid4())
    database_path = tmp_path / "legacy-scan-history.sqlite3"
    monkeypatch.setenv("SCAMSHIELD_HISTORY_DB_PATH", str(database_path))
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE scan_history (
                scan_id TEXT PRIMARY KEY,
                scan_type TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                risk_level TEXT NOT NULL,
                predicted_class TEXT,
                model_confidence REAL,
                warning_signs TEXT NOT NULL,
                risk_indicators TEXT NOT NULL,
                recommendations TEXT NOT NULL,
                explanation TEXT NOT NULL,
                details TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            INSERT INTO scan_history VALUES (?, 'message', '2026-01-01T00:00:00Z',
                'unconfirmed', NULL, NULL, '[]', '[]', '[]', 'legacy', '{}')
            """,
            (legacy_scan_id,),
        )

    scan_history.initialize_database()

    token = supabase_token_factory(USER_A)
    with TestClient(
        main.app,
        headers={"Authorization": f"Bearer {token}"},
    ) as client:
        assert client.get("/api/scan-history").json()["total"] == 0
        assert client.get(f"/api/scan-history/{legacy_scan_id}").status_code == 404
        assert client.delete("/api/scan-history").json()["deleted_count"] == 0
    with sqlite3.connect(scan_history.get_database_path()) as connection:
        row = connection.execute(
            "SELECT owner_id, explanation FROM scan_history WHERE scan_id = ?",
            (legacy_scan_id,),
        ).fetchone()
    assert row == (None, "legacy")
