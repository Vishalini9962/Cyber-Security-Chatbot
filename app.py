from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
import requests
import os
import base64
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Question(BaseModel):
    query: str

# OLLAMA CONFIGURATION
OLLAMA_URL = "http://localhost:11434/api/chat"
TEXT_MODEL = "llama3"
VISION_MODEL = "llava"


# =========================
# TEXT QUESTION ENDPOINT
# =========================
@app.post("/ask")
def ask_bot(q: Question):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": TEXT_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": """
You are a Cyber Resilience Chatbot for a cybersecurity platform.

RESPONSE RULES:
- Be concise and clear.
- Use Markdown formatting for better readability (bold, lists, tables).
- No long winded theory or storytelling.
- Use bullet points for steps or features.
- If the user asks for comparisons, use a Markdown table.
- If expected output is needed, provide a clear, one-line example.

FORMAT:
- Ensure columns are properly aligned in tables.
- Use clear headings if necessary.
- No emojis.
"""
                    },
                    {
                        "role": "user",
                        "content": q.query
                    }
                ],
                "stream": False
            }
        )
        res_data = response.json()
        
        # Format response to match existing frontend expectation
        return {
            "choices": [
                {
                    "message": {
                        "content": res_data.get("message", {}).get("content", "Error: No content from Ollama")
                    }
                }
            ]
        }
    except Exception as e:
        return {"error": str(e), "choices": [{"message": {"content": "Failed to connect to Ollama. Ensure it is running."}}]}



# =========================
# IMAGE QUESTION ENDPOINT
# =========================
@app.post("/ask-image")
async def ask_image(file: UploadFile = File(...)):
    try:
        # read image bytes
        img_bytes = await file.read()

        # convert to base64
        b64_img = base64.b64encode(img_bytes).decode("utf-8")

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": VISION_MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": "Analyze this image and explain what you see in a cybersecurity context if relevant.",
                        "images": [b64_img]
                    }
                ],
                "stream": False
            }
        )
        res_data = response.json()

        # Format response to match existing frontend expectation
        return {
            "choices": [
                {
                    "message": {
                        "content": res_data.get("message", {}).get("content", "Error: No content from vision model")
                    }
                }
            ]
        }
    except Exception as e:
        return {"error": str(e), "choices": [{"message": {"content": "Failed to connect to Ollama. Ensure it is running."}}]}
