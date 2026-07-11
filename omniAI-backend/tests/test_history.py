import pytest
from unittest.mock import MagicMock

def test_get_history(client, mock_cursor):
    mock_cursor.fetchall.return_value = [
        {
            "id": "session-1",
            "title": "First Session",
            "model": "chatgpt",
            "updated_at": "2026-07-11 12:00:00",
            "preview": "Hello!"
        }
    ]
    response = client.get("/api/history")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == "session-1"
    assert response.json()[0]["preview"] == "Hello!"

def test_get_session_success(client, mock_cursor):
    # First query fetches session
    mock_cursor.fetchone.return_value = {
        "id": "session-1",
        "title": "First Session",
        "model": "chatgpt"
    }
    # Second query fetches messages
    mock_cursor.fetchall.return_value = [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello!"}
    ]
    
    response = client.get("/api/history/session-1")
    assert response.status_code == 200
    assert response.json()["id"] == "session-1"
    assert len(response.json()["messages"]) == 2
    assert response.json()["messages"][0]["role"] == "user"

def test_get_session_not_found(client, mock_cursor):
    # Session not found
    mock_cursor.fetchone.return_value = None
    
    response = client.get("/api/history/session-1")
    assert response.status_code == 404
    assert response.json()["detail"] == "Session not found"

def test_save_chat(client, mock_cursor):
    payload = {
        "id": "session-1",
        "title": "First Session",
        "model": "chatgpt",
        "messages": [
            {"role": "user", "content": "Hi"},
            {"role": "assistant", "content": "Hello!"}
        ]
    }
    response = client.post("/api/history", json=payload)
    assert response.status_code == 200
    assert response.json() == {"status": "saved"}
    
    # Verify execute calls were made
    assert mock_cursor.execute.call_count >= 3  # 1 for session, 1 for delete, 2 for messages

def test_delete_history_success(client, mock_cursor):
    # Session exists
    mock_cursor.fetchone.return_value = {"id": "session-1"}
    
    response = client.delete("/api/history/session-1")
    assert response.status_code == 200
    assert response.json() == {"status": "deleted"}
    
    assert mock_cursor.execute.call_count >= 3  # 1 for check, 1 for delete messages, 1 for delete session

def test_delete_history_not_found(client, mock_cursor):
    # Session does not exist
    mock_cursor.fetchone.return_value = None
    
    response = client.delete("/api/history/session-1")
    assert response.status_code == 404
    assert response.json()["detail"] == "Session not found"
