# Simple rule-based conversation manager that asks a series of questions
# and collects preferences into session['prefs'].
from typing import Dict

FLOW = [
    {"key": "greet", "text": "Hi! I'm your product guide. What type of product are you looking for (e.g., headphones, shoes, phone)?", "field": "category"},
    {"key": "budget", "text": "What's your budget? (e.g., 5000, 15000, or 'no limit')", "field": "budget"},
    {"key": "brand", "text": "Any brand preference? (you can say 'any')", "field": "brand"},
    {"key": "features", "text": "Any must-have features? (e.g., noise-cancelling, wireless, waterproof) or 'no'", "field": "features"},
    {"key": "done", "text": "Thanks — let me find the best matches for you.", "field": None}
]

class ConversationManager:
    def __init__(self):
        self.flow = FLOW

    def next(self, user_message: str, session: Dict):
        # session holds progress index and collected prefs
        if session is None:
            session = {}
        progress = session.get("progress", 0)
        prefs = session.get("prefs", {})
        # If very first message indicates a category, treat accordingly
        if progress == 0 and user_message and user_message.lower() not in ["hi","hello","hey","start"]:
            prefs["category"] = user_message
            progress = 1
            session.update({"progress": progress, "prefs": prefs})

        # If still within flow, ask next question
        if progress < len(self.flow):
            current = self.flow[progress]
            # If previous question expected an answer, save it
            if progress > 0:
                prev = self.flow[progress-1]
                field = prev.get("field")
                if field:
                    # store answer from last message into prefs
                    prefs[field] = user_message
                    session["prefs"] = prefs
            # If we've reached the final step (done), return recommend action
            if current["key"] == "done":
                return {"action":"recommend", "text": current["text"], "preferences": prefs}
            # Else ask the question
            session["progress"] = progress + 1
            return {"action":"ask", "text": current["text"], "session": session}
        # fallback
        return {"action":"recommend", "text": "Let me recommend based on what I have.", "preferences": prefs}