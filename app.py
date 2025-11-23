from fastapi import FastAPI, Request
from pydantic import BaseModel
from utils.conversation_manager import ConversationManager
from utils.recommender import Recommender
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Product Recommendation Chatbot Demo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatPayload(BaseModel):
    message: str
    session: dict = None

# initialize with product catalog file (dummy data)
recommender = Recommender("product_catalog.json")
convo = ConversationManager()

@app.post("/chat")
async def chat(payload: ChatPayload):
    session = payload.session or {}
    user_message = payload.message.strip()
    step = convo.next(user_message, session)
    if step["action"] == "ask":
        return {"reply": step["text"], "session": step.get("session", session)}
    if step["action"] == "recommend":
        prefs = step.get("preferences", {})
        products = recommender.recommend(prefs, top_k=6)
        return {"reply": "Here are some matches based on your answers.", "products": products, "session": {}}
    return {"reply": "Sorry, I didn't understand that.", "session": session}