import pytest
import io

def test_upload_txt_success(client):
    file_content = b"This is a test document with some readable text."
    file_data = {"file": ("test.txt", io.BytesIO(file_content), "text/plain")}
    
    response = client.post("/api/upload", files=file_data)
    assert response.status_code == 200
    assert response.json()["filename"] == "test.txt"
    assert response.json()["text"].strip() == "This is a test document with some readable text."
    assert response.json()["type"] == "document"

def test_upload_image_success(client):
    file_content = b"fake-png-content"
    file_data = {"file": ("test.png", io.BytesIO(file_content), "image/png")}
    
    response = client.post("/api/upload", files=file_data)
    assert response.status_code == 200
    assert response.json()["filename"] == "test.png"
    assert response.json()["type"] == "image"
    assert "data:image/png;base64," in response.json()["data_uri"]

def test_upload_unsupported_type(client):
    file_content = b"some contents"
    file_data = {"file": ("test.exe", io.BytesIO(file_content), "application/octet-stream")}
    
    response = client.post("/api/upload", files=file_data)
    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]

def test_upload_empty_file(client):
    # An empty txt file
    file_content = b""
    file_data = {"file": ("test.txt", io.BytesIO(file_content), "text/plain")}
    
    response = client.post("/api/upload", files=file_data)
    assert response.status_code == 400
    assert "empty or contains no readable text" in response.json()["detail"]

def test_upload_oversized_file(client):
    # Create 11 MB of fake content (max allowed is 10 MB)
    file_content = b"A" * (11 * 1024 * 1024)
    file_data = {"file": ("test.txt", io.BytesIO(file_content), "text/plain")}
    
    response = client.post("/api/upload", files=file_data)
    assert response.status_code == 413
    assert "File too large" in response.json()["detail"]
