import os
os.environ["STREAMLIT_SERVER_HEADLESS"] = "true"
os.environ["STREAMLIT_SERVER_PORT"] = "8501"
os.environ["STREAMLIT_SERVER_ADDRESS"] = "0.0.0.0"

import streamlit as st
from datetime import datetime
from utils import load_file, text_splitting, retrieving

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "db" not in st.session_state:
    st.session_state.db = None

if "file_name" not in st.session_state:
    st.session_state.file_name = None

if "code_loaded" not in st.session_state:
    st.session_state.code_loaded = False

if "user_input" not in st.session_state:
    st.session_state.user_input = ""

if "system_added" not in st.session_state:
    st.session_state.chat_history.append({
        "role": "system",
        "content": "You are a senior code debugger with deep understanding of software.",
        "ts": datetime.utcnow().isoformat()
    })
    st.session_state.system_added = True


def send_message():
    query = st.session_state.get("user_input", "").strip()
    if not query:
        return
    
    st.session_state.chat_history.append({
        "role": "user",
        "content": query,
        "ts": datetime.utcnow().isoformat(),
    })

    history_text = "\n".join(
        f"{'User' if m['role']=='user' else 'AI'}: {m['content']}"
        for m in st.session_state.chat_history[-12:]
        if m["role"] != "system"
    )

    try:
        response = retrieving(st.session_state.db, query, history_text)
        if not response:
            response = "[Empty response]"
    except Exception as e:
        response = f"[ERROR]: {e}"

    st.session_state.chat_history.append({
        "role": "assistant",
        "content": response,
        "ts": datetime.utcnow().isoformat(),
    })

    st.session_state.user_input = ""



st.title("🐛 AI Code Debugger (RAG powered)")

st.write("Upload code or paste code. Then ask questions — the AI will answer using RAG + memory.")

st.sidebar.title("📂 Code Upload")

mode = st.sidebar.radio("Select input method:", ["Upload File", "Paste Code"])

if mode == "Upload File":
    uploaded = st.sidebar.file_uploader("Upload code file", type=["py","js","java","cpp","c","ts"])
    if uploaded:
        if st.sidebar.button("Index File"):
            path = f"tmp_{uploaded.name}"
            with open(path, "wb") as f:
                f.write(uploaded.getbuffer())
            text = load_file(path)
            st.session_state.db = text_splitting(text)
            st.session_state.file_name = uploaded.name
            st.session_state.code_loaded = True
            os.remove(path)
            st.sidebar.success("Indexed successfully!")

else:
    code = st.sidebar.text_area("Paste your code here")
    if code.strip():
        if st.sidebar.button("Index Code"):
            st.session_state.db = text_splitting(code)
            st.session_state.file_name = "Pasted Code"
            st.session_state.code_loaded = True
            st.sidebar.success("Indexed successfully!")

st.subheader("💬 Chat")

chat_box = st.container()

with chat_box:
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"**You:** {msg['content']}")
        elif msg["role"] == "assistant":
            st.markdown(f"**AI:** {msg['content']}")

st.text_input("Ask something:", key="user_input")
st.button("Send", on_click=send_message)



st.markdown("---")
st.caption("Powered by Streamlit • LangChain • OpenAI")
