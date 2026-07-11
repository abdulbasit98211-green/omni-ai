import pytest
import json
from unittest.mock import patch, AsyncMock, MagicMock

def test_chat_non_stream_success(client):
    # Mock agents.orchestrator.route — now returns (result, routed_model, route_reason)
    with patch("routers.chat.route", new_callable=AsyncMock) as mock_route:
        mock_route.return_value = ("Hello from the mocked AI!", None, None)

        payload = {
            "model": "chatgpt",
            "messages": [{"role": "user", "content": "Hi"}],
            "stream": False
        }
        response = client.post("/api/chat", json=payload)

        assert response.status_code == 200
        assert response.json()["content"] == "Hello from the mocked AI!"
        assert response.json()["model"] == "chatgpt"

def test_chat_stream_success(client):
    # Mock agents.orchestrator.route to return an async generator + routing metadata
    async def mock_generator():
        yield "Hello"
        yield " world"
        yield "!"

    with patch("routers.chat.route", new_callable=AsyncMock) as mock_route:
        mock_route.return_value = (mock_generator(), None, None)

        payload = {
            "model": "chatgpt",
            "messages": [{"role": "user", "content": "Hi"}],
            "stream": True
        }

        response = client.post("/api/chat", json=payload)

        assert response.status_code == 200
        assert "text/event-stream" in response.headers["content-type"]

        # Verify the SSE structure
        lines = response.text.strip().split("\n\n")
        assert len(lines) == 3

        data0 = json.loads(lines[0].replace("data: ", ""))
        data1 = json.loads(lines[1].replace("data: ", ""))
        data2 = json.loads(lines[2].replace("data: ", ""))

        assert data0["content"] == "Hello"
        assert data1["content"] == " world"
        assert data2["content"] == "!"

def test_chat_internal_server_error(client):
    # Simulate an orchestrator exception
    with patch("routers.chat.route", side_effect=Exception("Failed to reach LLM")):
        payload = {
            "model": "chatgpt",
            "messages": [{"role": "user", "content": "Hi"}],
            "stream": False
        }
        response = client.post("/api/chat", json=payload)
        
        assert response.status_code == 500
        assert response.json() == {"error": "Internal server error"}
