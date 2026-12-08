"""
Unit tests for database operations.

Tests the AnalysisLog model and database operations.
"""

import pytest
import json
from datetime import datetime
from sqlmodel import Session, create_engine, SQLModel
from app.database import AnalysisLog


@pytest.fixture
def test_engine():
    """Create in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture
def session(test_engine):
    """Create a database session for testing."""
    with Session(test_engine) as session:
        yield session


class TestDatabase:
    """Tests for database operations"""

    def test_create_analysis_log(self, session):
        """
        Test creating a new AnalysisLog entry.
        """
        log = AnalysisLog(
            session_id="test-session-123",
            chunk_index=0,
            transcription="Hello, this is a test call",
            status="MONITORING",
            severity_score=0.2,
            reason="No risk indicators detected",
            keywords_json=json.dumps(["hello", "test"])
        )

        session.add(log)
        session.commit()
        session.refresh(log)

        assert log.id is not None
        assert log.session_id == "test-session-123"
        assert log.chunk_index == 0
        assert log.status == "MONITORING"
        assert log.severity_score == 0.2

    def test_query_by_session_id(self, session):
        """
        Test querying logs by session_id.
        """
        # Create multiple logs for same session
        log1 = AnalysisLog(
            session_id="session-abc",
            chunk_index=0,
            transcription="Chunk 1",
            status="MONITORING",
            severity_score=0.1,
            reason="Safe",
            keywords_json="[]"
        )
        log2 = AnalysisLog(
            session_id="session-abc",
            chunk_index=1,
            transcription="Chunk 2",
            status="SCAM",
            severity_score=0.9,
            reason="High risk",
            keywords_json="[]"
        )
        log3 = AnalysisLog(
            session_id="session-xyz",
            chunk_index=0,
            transcription="Different session",
            status="MONITORING",
            severity_score=0.3,
            reason="Safe",
            keywords_json="[]"
        )

        session.add_all([log1, log2, log3])
        session.commit()

        # Query logs for session-abc
        logs = session.query(AnalysisLog).filter(
            AnalysisLog.session_id == "session-abc"
        ).all()

        assert len(logs) == 2
        assert all(log.session_id == "session-abc" for log in logs)

    def test_keywords_json_storage(self, session):
        """
        Test storing and retrieving keywords as JSON.
        """
        keywords = ["urgent", "bank account", "verify"]
        keywords_json = json.dumps(keywords)

        log = AnalysisLog(
            session_id="test-session",
            chunk_index=0,
            transcription="Test",
            status="SCAM",
            severity_score=0.8,
            reason="Keywords detected",
            keywords_json=keywords_json
        )

        session.add(log)
        session.commit()
        session.refresh(log)

        # Retrieve and parse keywords
        retrieved_keywords = json.loads(log.keywords_json)
        assert retrieved_keywords == keywords
        assert "urgent" in retrieved_keywords

    def test_timestamp_auto_generated(self, session):
        """
        Test that timestamp is automatically set.
        """
        before = datetime.now()

        log = AnalysisLog(
            session_id="test-session",
            chunk_index=0,
            transcription="Test",
            status="MONITORING",
            severity_score=0.5,
            reason="Test",
            keywords_json="[]"
        )

        session.add(log)
        session.commit()
        session.refresh(log)

        after = datetime.now()

        assert log.timestamp is not None
        assert before <= log.timestamp <= after

    def test_multiple_chunks_same_session(self, session):
        """
        Test storing multiple chunks for a single call session.
        """
        session_id = "call-session-001"

        # Simulate 5 audio chunks processed
        for i in range(5):
            log = AnalysisLog(
                session_id=session_id,
                chunk_index=i,
                transcription=f"Chunk {i} transcription",
                status="MONITORING" if i < 3 else "SCAM",
                severity_score=0.1 * (i + 1),
                reason=f"Analysis for chunk {i}",
                keywords_json=json.dumps([f"keyword{i}"])
            )
            session.add(log)

        session.commit()

        # Query all chunks for this session
        logs = session.query(AnalysisLog).filter(
            AnalysisLog.session_id == session_id
        ).order_by(AnalysisLog.chunk_index).all()

        assert len(logs) == 5
        assert [log.chunk_index for log in logs] == [0, 1, 2, 3, 4]
        assert logs[0].status == "MONITORING"
        assert logs[4].status == "SCAM"

    def test_severity_score_range(self, session):
        """
        Test that severity scores are stored correctly (0.0 to 1.0).
        """
        log_low = AnalysisLog(
            session_id="test",
            chunk_index=0,
            transcription="Safe call",
            status="MONITORING",
            severity_score=0.0,
            reason="Safe",
            keywords_json="[]"
        )

        log_high = AnalysisLog(
            session_id="test",
            chunk_index=1,
            transcription="Scam call",
            status="SCAM",
            severity_score=1.0,
            reason="Definite scam",
            keywords_json="[]"
        )

        session.add_all([log_low, log_high])
        session.commit()

        logs = session.query(AnalysisLog).filter(
            AnalysisLog.session_id == "test"
        ).all()

        assert logs[0].severity_score == 0.0
        assert logs[1].severity_score == 1.0

    def test_update_analysis_log(self, session):
        """
        Test updating an existing log entry.
        """
        log = AnalysisLog(
            session_id="test",
            chunk_index=0,
            transcription="Initial",
            status="MONITORING",
            severity_score=0.3,
            reason="Initial reason",
            keywords_json="[]"
        )

        session.add(log)
        session.commit()
        log_id = log.id

        # Update the log
        log.status = "SCAM"
        log.severity_score = 0.9
        log.reason = "Updated after re-analysis"
        session.commit()

        # Retrieve updated log
        updated_log = session.get(AnalysisLog, log_id)
        assert updated_log.status == "SCAM"
        assert updated_log.severity_score == 0.9
        assert updated_log.reason == "Updated after re-analysis"

    def test_delete_analysis_log(self, session):
        """
        Test deleting a log entry.
        """
        log = AnalysisLog(
            session_id="test",
            chunk_index=0,
            transcription="To be deleted",
            status="MONITORING",
            severity_score=0.5,
            reason="Test",
            keywords_json="[]"
        )

        session.add(log)
        session.commit()
        log_id = log.id

        # Delete the log
        session.delete(log)
        session.commit()

        # Verify deleted
        deleted_log = session.get(AnalysisLog, log_id)
        assert deleted_log is None
