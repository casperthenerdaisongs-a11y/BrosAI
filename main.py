import os
import json
import re
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="BROS AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE = os.path.dirname(os.path.abspath(__file__))
KNOWLEDGE_FILE = os.path.join(
    BASE, "knowledge", "bros_knowledge.json"
)

STOPWORDS = {
    "the", "and", "for", "that", "this", "with",
    "what", "how", "who", "where", "when",
    "de", "het", "een", "en", "van", "voor",
    "met", "wat", "hoe", "wie", "waar", "zijn"
}

def load_knowledge():
    try:
        with open(KNOWLEDGE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return []

    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in ["questions", "knowledge", "records", "entries"]:
            if isinstance(data.get(key), list):
                return data[key]

    return []

def normalize(text):
    text = str(text).lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def tokens(text):
    return [
        word for word in normalize(text).split()
        if len(word) > 2 and word not in STOPWORDS
    ]

def similarity(a, b):
    first = set(tokens(a))
    second = set(tokens(b))

    if not first or not second:
        return 0

    return len(first & second) / len(first | second)

def understand(question):
    text = normalize(question)

    if text in ["hi", "hello", "hey", "hoi", "hallo"]:
        return {"intent": "greeting", "keywords": tokens(question)}

    if text in ["who are you", "wie ben jij", "what are you"]:
        return {"intent": "identity", "keywords": tokens(question)}

    return {"intent": "general", "keywords": tokens(question)}

def answer_question(question):
    info = understand(question)

    if info["intent"] == "greeting":
        return "Hello! I'm BROS AI. How can I help you?"

    if info["intent"] == "identity":
        return "I'm BROS AI, your AI assistant."

    records = load_knowledge()
    best_answer = None
    best_score = 0

    for record in records:
        if not isinstance(record, dict):
            continue

        q = str(record.get("question", ""))
        answer = str(record.get("answer", ""))

        if not q or not answer:
            continue

        score = similarity(question, q)

        if record.get("verified") is True:
            score += 0.03

        if score > best_score:
            best_score = score
            best_answer = answer

    if best_answer and best_score >= 0.30:
        return best_answer

    return (
        "I understand your question, but I don't have "
        "enough matching knowledge yet. Please explain "
        "a little more so I can help."
    )

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {"name": "BROS AI", "status": "online"}

@app.get("/health")
def health():
    return {
        "status": "online",
        "language_engine": "connected"
    }

@app.post("/chat")
def chat(request: ChatRequest):
    answer = answer_question(request.message)

    return {
        "answer": answer,
        "reply": answer,
        "language_engine": "connected"
    }
