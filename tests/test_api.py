"""
Unit tests for API endpoints in the AI server.

Tests the FastAPI endpoints:
- POST /trigger_processing
- GET /status/{session_id}
"""

import pytest
import sys
from unittest.mock import MagicMock

# CRITICAL: Mock heavy imports BEFORE importing server
# This prevents torch/whisper from loading
mock_audio_processor = MagicMock()
sys.modules['app.audio_processor'] = mock_audio_processor


# Mock AudioProcessor class
class MockAudioProcessor:
    def __init__(self, probability_cache=None):
        self.probability_cache = probability_cache or {}

    def get_file_path_by_id(self, audio_id: int):
        """Mock file path resolver."""
        if audio_id == 1:
            return "recordings/test_audio.wav"
        elif audio_id == 2:
            return "recordings/another_audio.wav"
        return None

    async def process_audio(self, file_path: str, session_id: str):
        """Mock audio processing - just update cache."""
        if self.probability_cache is not None:
            self.probability_cache[session_id] = {
                "status": "MONITORING",
                "probability": 0.3,
                "transcription": "Mock transcription for testing"
            }


# Set the mock class
mock_audio_processor.AudioProcessor = MockAudioProcessor


@pytest.fixture
def client():
    """Create test client with mocked AudioProcessor."""
    from fastapi.testclient import TestClient
    from app.server import app

    return TestClient(app)


class TestAPI:
    """Tests for FastAPI endpoints"""

    def test_trigger_processing_success(self, client):
        """
        Test POST /trigger_processing with valid audio_id.
        """
        response = client.post("/trigger_processing", json={"audio_id": 1})

        assert response.status_code == 200
        data = response.json()

        assert "message" in data
        assert data["message"] == "Processing started"
        assert "session_id" in data
        assert "file" in data
        assert data["file"] == "test_audio.wav"

    def test_trigger_processing_invalid_audio_id(self, client):
        """
        Test POST /trigger_processing with invalid audio_id (404).
        """
        response = client.post("/trigger_processing", json={"audio_id": 999})

        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "No file found for ID 999" in data["detail"]

    def test_get_status_waiting(self, client):
        """
        Test GET /status/{session_id} for non-existent session (WAITING).
        """
        fake_session_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/status/{fake_session_id}")

        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "WAITING"
        assert data["probability"] == 0.0

    def test_trigger_processing_missing_audio_id(self, client):
        """
        Test POST /trigger_processing without audio_id (validation error).
        """
        response = client.post("/trigger_processing", json={})

        assert response.status_code == 422  # Unprocessable Entity (validation error)

    def test_multiple_processing_requests(self, client):
        """
        Test multiple processing requests create different session IDs.
        """
        response1 = client.post("/trigger_processing", json={"audio_id": 1})
        response2 = client.post("/trigger_processing", json={"audio_id": 2})

        assert response1.status_code == 200
        assert response2.status_code == 200

        session_id_1 = response1.json()["session_id"]
        session_id_2 = response2.json()["session_id"]

        # Should be different UUIDs
        assert session_id_1 != session_id_2
