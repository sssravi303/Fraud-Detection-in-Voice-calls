"""
pytest configuration and fixtures for ScamShield AI testing.
"""

import pytest
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

@pytest.fixture
def mock_audio_processor(monkeypatch):
    """Mock the heavy AudioProcessor to avoid loading Whisper/LLM models."""

    class MockAudioProcessor:
        def __init__(self, probability_cache=None):
            self.probability_cache = probability_cache or {}

        def get_file_path_by_id(self, audio_id: int):
            """Mock file path resolver."""
            if audio_id == 1:
                return "recordings/test_audio.wav"
            return None

        async def process_audio(self, file_path: str, session_id: str):
            """Mock audio processing - just update cache."""
            if self.probability_cache is not None:
                self.probability_cache[session_id] = {
                    "status": "MONITORING",
                    "probability": 0.3,
                    "transcription": "This is a test transcription"
                }

    return MockAudioProcessor
