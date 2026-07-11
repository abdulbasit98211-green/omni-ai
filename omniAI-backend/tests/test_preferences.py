"""
tests/test_preferences.py — Phase 2 preference persistence tests.
"""

import pytest
from unittest.mock import patch


def test_save_preference_success(client, mock_cursor):
    mock_cursor.fetchone.return_value = None  # no SELECT needed

    payload = {
        "prompt": "Write a Python sort",
        "winner_model": "claude",
        "loser_model": "chatgpt",
    }
    response = client.post("/api/preferences", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "saved"
    assert "id" in body

    # Verify INSERT was called
    insert_call = mock_cursor.execute.call_args_list[-1]
    sql = insert_call[0][0]
    assert "INSERT INTO model_preferences" in sql


def test_save_preference_same_winner_loser(client, mock_cursor):
    payload = {
        "prompt": "Test prompt",
        "winner_model": "claude",
        "loser_model": "claude",
    }
    response = client.post("/api/preferences", json=payload)
    assert response.status_code == 422
    assert "differ" in response.json()["detail"].lower()


def test_save_preference_missing_models(client, mock_cursor):
    payload = {
        "prompt": "Test prompt",
        "winner_model": "",
        "loser_model": "chatgpt",
    }
    response = client.post("/api/preferences", json=payload)
    assert response.status_code == 422


def test_save_preference_scoped_to_user(mock_cursor):
    """Different users get separate rows — verify user_id is in the INSERT args."""
    from main import app
    from core.auth import require_user
    from fastapi.testclient import TestClient

    mock_cursor.reset_mock()

    app.dependency_overrides[require_user] = lambda: "user-xyz-999"
    with TestClient(app) as c:
        payload = {"prompt": "some prompt", "winner_model": "gemini", "loser_model": "grok"}
        resp = c.post("/api/preferences", json=payload)
        assert resp.status_code == 200

    app.dependency_overrides[require_user] = lambda: "test-user-123"

    # Find the INSERT call and assert user_id == "user-xyz-999"
    insert_calls = [
        call
        for call in mock_cursor.execute.call_args_list
        if call.args and "INSERT INTO model_preferences" in str(call.args[0])
    ]
    assert insert_calls, "Expected an INSERT INTO model_preferences call"
    # args tuple is (id, user_id, prompt, winner, loser)
    insert_args = insert_calls[-1].args[1]
    assert insert_args[1] == "user-xyz-999", f"Expected user-xyz-999, got {insert_args[1]!r}"

