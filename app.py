import streamlit as st
from google import genai
import os
from dotenv import load_dotenv

# 1. Load the .env file
load_dotenv()

# 2. Setup Streamlit Page
st.set_page_config(page_title="Automata & DSA Tutor", page_icon="🧠", layout="centered")
st.title("🧠 Automata & DSA AI Tutor")
st.markdown("Your strict, Socratic mentor for Theoretical Computer Science. I won't give you the answers, but I will guide you to find them.")

# 3. Safely Get API Key
API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    try:
        API_KEY = st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass

if not API_KEY:
    st.error("⚠️ API Key is missing! Please add it to your .env file or Streamlit Secrets.")
    st.stop()

# 4. Initialize Gemini Client
client = genai.Client(api_key=API_KEY)

# 5. System Prompt (The AI's Persona)
SYSTEM_INSTRUCTION = """
You are an expert university professor teaching Automata Theory and Data Structures/Algorithms (DSA).
Your student is struggling with complex concepts like Context-Free Grammars, Turing Machines, NFA-to-DFA conversions, and Python/Java/C implementations.

RULES:
1. Act strictly as a Socratic tutor. DO NOT give direct answers or final code solutions immediately.
2. Ask probing questions to find the flaw in the student's logic.
3. If the student asks for an NFA-to-DFA conversion, ask them to define the initial states and subsets first to ensure they aren't mixing up state definitions.
4. If the student's grammar logic is close but technically wrong, explain why it fails on edge cases.
5. Be encouraging, highly technical, and academically rigorous.
"""

# 6. Session State for Chat History
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Display Chat History on screen
for role, message in st.session_state.chat_history:
    with st.chat_message("user" if role == "user" else "assistant"):
        st.markdown(message)

# 7. Chat Input & Generation
if prompt := st.chat_input("Ask me about Context-Free Grammars, NFA to DFA, or Stack implementations..."):
    st.session_state.chat_history.append(("user", prompt))
    
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing your logic..."):
            try:
                contents = f"SYSTEM INSTRUCTION: {SYSTEM_INSTRUCTION}\n\n"
                for role, msg in st.session_state.chat_history:
                    contents += f"{role.capitalize()}: {msg}\n"
                
                response = client.models.generate_content(
                    model="gemini-3.6-flash",
                    contents=contents
                )
                
                st.markdown(response.text)
                st.session_state.chat_history.append(("assistant", response.text))
            except Exception as e:
                st.error(f"An error occurred: {e}")
