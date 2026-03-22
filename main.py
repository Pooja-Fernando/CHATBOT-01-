from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import requests
import os

app = FastAPI()

# Allow frontend to connect to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Groq API settings
# IMPORTANT: Set your GROQ_API_KEY as an environment variable in your hosting provider
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
URL = "https://api.groq.com/openai/v1/chat/completions"
HEADERS = {
    "Authorization": f"Bearer {GROQ_API_KEY}",
    "Content-Type": "application/json"
}

# store chat history
messages = []

# request body
class ChatRequest(BaseModel):
    message: str

# home route
@app.get("/")
def home():
    if os.path.exists("index.html"):
        return FileResponse("index.html")
    return {"status": "Chatbot API is running!"}

# chat route
@app.post("/chat")
def chat(request: ChatRequest):
    messages.append({
        "role": "user",
        "content": request.message
    })

    body = {
        "model": "llama-3.1-8b-instant",
        "max_tokens": 512,
        "messages": messages
    }

    try:
        response = requests.post(URL, headers=HEADERS, json=body)
        data = response.json()

        if response.status_code != 200:
            error_msg = data.get("error", {}).get("message", "Groq API error")
            return {"error": error_msg, "status_code": response.status_code}

        reply = data["choices"][0]["message"]["content"]

        messages.append({
            "role": "assistant",
            "content": reply
        })

        return {
            "user": request.message,
            "bot": reply
        }
    except Exception as e:
        return {"error": str(e), "status_code": 500}

# reset route
@app.post("/reset")
def reset():
    messages.clear()
    return {"status": "Conversation reset!"}