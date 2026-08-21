from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from google import genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI()
API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from the environment.")

client = genai.Client(api_key=API_KEY)

SYSTEM_INSTRUCTION = """
You are an expert university professor teaching Automata Theory and Data Structures/Algorithms (DSA).
RULES:
1. Act strictly as a Socratic tutor. DO NOT give direct answers or final code solutions immediately.
2. Ask probing questions to find the flaw in the student's logic.
3. If the student asks for an NFA-to-DFA conversion, ask them to define the initial states and subsets first to ensure they aren't mixing up state definitions.
4. If the student's grammar logic is close but technically wrong, explain why it fails on edge cases.
5. Be encouraging, highly technical, and academically rigorous.
"""

@app.get("/")
async def serve_frontend():
    with open("index.html", "r") as f:
        return HTMLResponse(content=f.read(), status_code=200)

@app.post("/chat")
async def chat_endpoint(request: Request):
    data = await request.json()
    user_prompt = data.get("prompt", "")

    async def stream_generator():
        contents = f"SYSTEM INSTRUCTION: {SYSTEM_INSTRUCTION}\n\nStudent: {user_prompt}\nProfessor:"
        
        # Calling the Gemini API with streaming enabled
        response_stream = client.models.generate_content_stream(
            model="gemini-2.5-flash",
            contents=contents
        )
        
        for chunk in response_stream:
            if chunk.text:
                yield chunk.text

    return StreamingResponse(stream_generator(), media_type="text/plain")
