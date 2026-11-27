import streamlit as st
from google import genai
from google.genai import types

# 1. Page Setup
st.set_page_config(page_title="NOVA AI", page_icon="✨", layout="centered")

# 2. Load API Key Safely from Streamlit Secrets
api_key = st.secrets.get("GEMINI_API_KEY", "")
if not api_key:
    st.error("⚠️ API Key missing! Add GEMINI_API_KEY in Streamlit Cloud Secrets.")
    st.stop()

client = genai.Client(api_key=api_key)

# 3. Sidebar Settings & AI Modes
with st.sidebar:
    st.title("✨ NOVA AI")
    st.caption("Your Personal AI Assistant")
    
    mode = st.selectbox(
        "Choose AI Mode:",
        [
            "General Assistant",
            "Coding & Python Helper",
            "School Study Tutor",
            "Creative Story & Game Ideas"
        ]
    )
    
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

mode_prompts = {
    "General Assistant": "You are NOVA AI, a helpful, smart, and friendly AI assistant.",
    "Coding & Python Helper": "You are NOVA AI, an expert coding tutor. Explain code simply with clean examples.",
    "School Study Tutor": "You are NOVA AI, a patient school tutor. Break down concepts step by step.",
    "Creative Story & Game Ideas": "You are NOVA AI, an imaginative game designer and storyteller."
}

# 4. Initialize Chat Memory
if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("✨ NOVA AI")
st.caption(f"Current Mode: **{mode}**")

# 5. Display Previous Chat Messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 6. Chat Input Box
if prompt := st.chat_input("Ask NOVA AI anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""
        
        history = [
            types.Content(
                role="user" if m["role"] == "user" else "model",
                parts=[types.Part.from_text(text=m["content"])]
            )
            for m in st.session_state.messages
        ]

        try:
            response = client.models.generate_content_stream(
                model="gemini-2.5-flash",
                contents=history,
                config=types.GenerateContentConfig(
                    system_instruction=mode_prompts[mode]
                )
            )
            for chunk in response:
                if chunk.text:
                    full_response += chunk.text
                    response_placeholder.markdown(full_response + "▌")
            response_placeholder.markdown(full_response)
            
            st.session_state.messages.append({"role": "assistant", "content": full_response})
        except Exception as e:
            st.error(f"Error: {e}")
