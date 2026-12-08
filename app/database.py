# app/database.py
import json
from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel, create_engine, Session

# 1. Define the Database Model
class AnalysisLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: str = Field(index=True)  # Links to the specific call
    timestamp: datetime = Field(default_factory=datetime.now)
    chunk_index: int
    
    # LLM Data
    transcription: str
    status: str
    severity_score: float
    reason: str
    keywords_json: str  # SQLite cannot store Arrays, so we store keywords as a JSON string

# 2. Setup SQLite Connection
SQLITE_FILE_NAME = "scamshield_logs.db"
sqlite_url = f"sqlite:///{SQLITE_FILE_NAME}"

# check_same_thread=False is needed for SQLite when used with FastAPI/Asyncio
engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)