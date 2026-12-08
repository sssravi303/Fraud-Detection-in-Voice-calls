import asyncio
import os
import sys
import threading
import uuid

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

sys.path.append(os.getcwd())
from app.audio_processor import AudioProcessor

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

probability_cache = {}
processor = AudioProcessor(probability_cache=probability_cache)


class TriggerRequest(BaseModel):
    audio_id: int


def run_background_process(file_path, session_id):
    asyncio.run(processor.process_audio(file_path, session_id))


@app.post("/trigger_processing")
async def trigger_processing(req: TriggerRequest):
    file_path = processor.get_file_path_by_id(req.audio_id)
    if not file_path:
        raise HTTPException(404, detail=f"No file found for ID {req.audio_id}")

    session_id = str(uuid.uuid4())
    thread = threading.Thread(
        target=run_background_process, args=(file_path, session_id)
    )
    thread.start()

    return {
        "message": "Processing started",
        "session_id": session_id,
        "file": os.path.basename(file_path),
    }


@app.get("/status/{session_id}")
async def get_status(session_id: str):
    data = probability_cache.get(session_id)
    if not data:
        return {"status": "WAITING", "probability": 0.0}
    return data


# --- FORCEFUL shutdown endpoint ---
@app.post("/shutdown")
async def shutdown():
    print("Shutdown triggered from frontend!")
    os._exit(0)  # Immediately kills the Python process
    return {"message": "Server stopping..."}  # This will likely never be sent


if __name__ == "__main__":
    print("🚀 Server running on port 5000...")
    import uvicorn

    uvicorn.run("app.server:app", host="localhost", port=5000, reload=False)
