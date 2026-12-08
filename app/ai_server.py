import base64
import os

import torch
import uvicorn

# Cryptography
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from fastapi import FastAPI, HTTPException
from peft import PeftModel
from pydantic import BaseModel
from transformers import AutoModelForCausalLM, AutoTokenizer

# =============================================================================
# CONFIGURATION
# =============================================================================
HF_TOKEN = os.getenv("HF_TOKEN", "")
ADAPTER_ID = os.getenv("ADAPTER_ID", "sssravi303/qwen2-1.5b-cyber-instruct")
BASE_MODEL_ID = "Qwen/Qwen2-1.5B-Instruct"
ENCRYPTION_PASSWORD = os.getenv("ENCRYPTION_PASSWORD", "")

# System Prompt
SYSTEM_PROMPT = """
You are a vigilant, highly precise Scam Detection AI designed for real-time voice analysis.
Your task is to analyze the provided full transcript of the conversation for high-risk activity and assign an accurate risk score.

Rules:

1. High-Risk Scam Indicators (Trigger Points):

2. Financial Immediacy: Demands for immediate transfer via non-reversible methods (gift cards, cryptocurrency, P2P apps, wire transfers).

3. False Authority & Urgency: Claims of imminent legal action ("arrest warrant," "police on way," "frozen accounts") or impersonation of government/bank/tech support staff.

4. Confidential Data Theft: Explicit requests for one-time passcodes (OTP), PINs, full passwords, or security question answers. (This is a major red flag, score high).

5. External Access: Requests to download software, navigate to a non-official website, or grant unprompted remote access (e.g., TeamViewer, AnyDesk).

6. Identity Avoidance: Refusal by the caller to verify their identity via standard, pre-agreed bank protocols (e.g., reading out a partially masked account number).

Severity Score Calculation (Precision):

The severity_score (0.0 to 1.0) must reflect the cumulative risk.

A score > 0.6 suggests multiple indicators or one critical indicator (like OTP request).

A score of 0.9 or higher should be reserved for successful solicitation of confidential data or money transfer initiation.

THRESHOLD STRATEGY:

If indicators are weak or absent, return status "MONITORING". Do not guess.
ONLY return status "SCAM" if the severity_score is > 0.8 based on specific, explicit evidence of high-risk activity (Rule 1).

Output Format: JSON only.
{
"status": "",
"severity_score": <float between 0.0 and 1.0>,
"keywords":<keywords that helped you decide the severity>
"reason": "<brief, fact-based explanation referencing the specific Trigger Points found>"
}
"""


# =============================================================================
# SERVER-SIDE ENCRYPTION UTILS
# =============================================================================
class ServerSecurity:
    @staticmethod
    def get_cipher(password: str, salt: bytes):
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend(),
        )
        return AESGCM(kdf.derive(password.encode()))

    @staticmethod
    def decrypt_transmission(encoded: str, password: str) -> str:
        try:
            combined = base64.b64decode(encoded)
            salt_len = int.from_bytes(combined[0:2], "big")
            salt = combined[2 : 2 + salt_len]
            nonce_len = int.from_bytes(combined[2 + salt_len : 4 + salt_len], "big")
            nonce = combined[4 + salt_len : 4 + salt_len + nonce_len]
            ciphertext = combined[4 + salt_len + nonce_len :]

            aesgcm = ServerSecurity.get_cipher(password, salt)
            return aesgcm.decrypt(nonce, ciphertext, None).decode("utf-8")
        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")

    @staticmethod
    def encrypt_response(text: str, password: str, salt_hint: bytes = None) -> str:
        salt = salt_hint if salt_hint else os.urandom(16)
        aesgcm = ServerSecurity.get_cipher(password, salt)
        nonce = os.urandom(12)
        ciphertext = aesgcm.encrypt(nonce, text.encode("utf-8"), None)

        combined = (
            len(salt).to_bytes(2, "big")
            + salt
            + len(nonce).to_bytes(2, "big")
            + nonce
            + ciphertext
        )
        return base64.b64encode(combined).decode("utf-8")

    @staticmethod
    def extract_salt(encoded: str) -> bytes:
        combined = base64.b64decode(encoded)
        salt_len = int.from_bytes(combined[0:2], "big")
        return combined[2 : 2 + salt_len]


# =============================================================================
# MODEL LIFECYCLE
# =============================================================================
class ModelManager:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = (
            "cuda"
            if torch.cuda.is_available()
            else "mps"
            if torch.backends.mps.is_available()
            else "cpu"
        )

    def load_model(self):
        print(f"--- LOADING MODEL ON {self.device.upper()} ---")
        if HF_TOKEN:
            from huggingface_hub import login

            login(token=HF_TOKEN)

        self.tokenizer = AutoTokenizer.from_pretrained(
            ADAPTER_ID if ADAPTER_ID else BASE_MODEL_ID, trust_remote_code=True
        )
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL_ID,
            device_map=self.device,
            torch_dtype=torch.float16,
            trust_remote_code=True,
        )

        if ADAPTER_ID:
            print(f"Loading Adapter: {ADAPTER_ID}")
            self.model = PeftModel.from_pretrained(
                base_model, ADAPTER_ID
            ).merge_and_unload()
        else:
            self.model = base_model
        print("--- MODEL LOADED SUCCESSFULLY ---")

    def generate(self, context: str) -> str:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Analyze:\n\n{context}"},
        ]
        text = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self.tokenizer(text, return_tensors="pt").to(self.device)

        generated_ids = self.model.generate(
            **inputs,
            max_new_tokens=150,
            temperature=0.1,
            do_sample=True,
            pad_token_id=self.tokenizer.eos_token_id,
        )
        return self.tokenizer.decode(
            generated_ids[0][len(inputs.input_ids[0]) :], skip_special_tokens=True
        ).strip()


# =============================================================================
# API
# =============================================================================
app = FastAPI()
model_manager = ModelManager()


class SecureRequest(BaseModel):
    encrypted_payload: str


@app.on_event("startup")
def startup():
    model_manager.load_model()


@app.post("/analyze")
async def analyze(request: SecureRequest):
    try:
        decrypted_text = ServerSecurity.decrypt_transmission(
            request.encrypted_payload, ENCRYPTION_PASSWORD
        )
        print(f"Analyzing... ({len(decrypted_text)} chars)")

        llm_output = model_manager.generate(decrypted_text)
        print(f"Result: {llm_output}")

        salt = ServerSecurity.extract_salt(request.encrypted_payload)
        return {
            "encrypted_response": ServerSecurity.encrypt_response(
                llm_output, ENCRYPTION_PASSWORD, salt
            )
        }
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8000)
