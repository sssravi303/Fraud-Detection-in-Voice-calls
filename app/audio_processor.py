import asyncio
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

import httpx
import torch
import whisper
from pydub import AudioSegment
from sqlmodel import Session

# Config & Encryption
from app.config import settings

# --- NEW: Import Database modules ---
from app.database import AnalysisLog, create_db_and_tables, engine
from app.utils.encryption import SecureAudioEncryption


class AudioProcessor:
    def __init__(self, probability_cache=None):
        self.audio_folder = settings.AUDIO_RECORDINGS_FOLDER
        self.chunks_folder = settings.AUDIO_CHUNKS_FOLDER
        self.chunk_seconds = settings.CHUNK_DURATION_SECONDS
        self.context_window_size = 3

        self.file_mapping = {
            0: "/Users/premshuksaha/untitled folder 8/scamshield/recordings/recording0.mp3",
            1: "/Users/premshuksaha/untitled folder 8/scamshield/recordings/recording1.mp3",
            2: "/Users/premshuksaha/untitled folder 8/scamshield/recordings/recording2.mp3",
        }

        self.ai_server_url = settings.AI_SERVER_URL
        self.client_encryptor = SecureAudioEncryption(
            password=settings.ENCRYPTION_PASSWORD
        )

        print("Loading Whisper model...")
        device = (
            "cuda"
            if torch.cuda.is_available()
            else "mps"
            if torch.backends.mps.is_available()
            else "cpu"
        )
        self.whisper_model = whisper.load_model("base", device=device)
        print("Whisper model loaded.")

        # Ensure DB tables exist on startup
        create_db_and_tables()

        Path(self.chunks_folder).mkdir(parents=True, exist_ok=True)
        self.probability_cache = probability_cache

    def get_file_path_by_id(self, audio_id):
        filename = self.file_mapping.get(int(audio_id))
        if not filename:
            return None

        path = Path(self.audio_folder) / filename
        return str(path) if path.exists() else None

    async def _send_to_ai_server(self, encrypted_payload: str) -> str:
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                resp = await client.post(
                    self.ai_server_url, json={"encrypted_payload": encrypted_payload}
                )
                resp.raise_for_status()
                return resp.json()["encrypted_response"]
            except Exception as e:
                print(f"AI Server connection failed: {e}")
                return ""

    def _extract_json(self, text):
        try:
            return json.loads(text)
        except:
            match = re.search(r"\{.*\}", text, re.DOTALL)
            return json.loads(match.group(0)) if match else {}

    async def process_chunk(self, chunk_path, trans_list, chunk_num, session_id):
        # 1. Transcribe
        res = await asyncio.to_thread(self.whisper_model.transcribe, chunk_path)
        text = res["text"].strip()
        trans_list.append(text)
        print(f"Chunk {chunk_num}: {text}")

        # 2. Encrypt Context
        context = " ".join(trans_list[-self.context_window_size :])
        enc_req = self.client_encryptor.encrypt_text(context)

        # 3. Get AI Analysis
        enc_resp = await self._send_to_ai_server(enc_req)

        # 4. Decrypt & Parse
        score = 0.0
        status = "MONITORING"
        reason = ""
        keywords = []

        if enc_resp:
            data = self._extract_json(self.client_encryptor.decrypt_text(enc_resp))
            score = data.get("severity_score", 0.0)
            status = data.get("status", "MONITORING")
            reason = data.get("reason", "")
            keywords = data.get("keywords", [])

        # 5. --- NEW: Save to SQLite Database ---
        try:
            with Session(engine) as db:
                log_entry = AnalysisLog(
                    session_id=session_id,
                    chunk_index=chunk_num,
                    transcription=text,
                    status=status,
                    severity_score=score,
                    reason=reason,
                    # Convert list ["A", "B"] to string '["A", "B"]' for SQLite
                    keywords_json=json.dumps(keywords),
                )
                db.add(log_entry)
                db.commit()
                print(f"Saved chunk {chunk_num} to DB")
        except Exception as e:
            print(f"Database Error: {e}")

        # 6. Update Cache (for Frontend)
        if self.probability_cache is not None:
            self.probability_cache[session_id] = {
                "probability": score,
                "is_scam": score >= 0.8,
                "status": status,
                "reason": reason,
                "transcription": text,
                "timestamp": datetime.now().isoformat(),
            }

        return score

    async def process_audio(self, audio_file, session_uuid):
        print(f"Starting Session {session_uuid} on {audio_file}")
        audio = AudioSegment.from_file(audio_file)
        chunk_ms = self.chunk_seconds * 1000
        session_dir = Path(self.chunks_folder) / session_uuid
        session_dir.mkdir(parents=True, exist_ok=True)

        transcripts = []

        for i, pos in enumerate(range(0, len(audio), chunk_ms)):
            chunk = audio[pos : pos + chunk_ms]
            chunk_path = session_dir / f"chunk_{i}.wav"
            chunk.export(str(chunk_path), format="wav")

            await self.process_chunk(str(chunk_path), transcripts, i, session_uuid)

            if pos + chunk_ms < len(audio):
                await asyncio.sleep(1)

        shutil.rmtree(session_dir)
        print(f"Session {session_uuid} Complete")
