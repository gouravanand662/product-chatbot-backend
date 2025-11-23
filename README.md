# Backend - Product Recommendation Chatbot Demo

## Overview
FastAPI backend that exposes a `/chat` endpoint. It runs a simple rule-based conversation manager
and a TF-IDF based recommender over a small dummy product catalog.

## Run (locally)
1. Create a virtualenv: `python -m venv venv && source venv/bin/activate`
2. Install: `pip install -r requirements.txt`
3. Start server: `uvicorn app:app --reload --port 8000`
4. Chat endpoint: POST http://localhost:8000/chat
   Body: {"message":"hi", "session": {}}

## Notes
- You can replace the recommender to use OpenAI embeddings or sentence-transformers.
- product_catalog.json contains dummy products. Edit to add your real catalog.