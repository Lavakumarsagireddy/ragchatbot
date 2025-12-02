import streamlit as st
import requests
import base64
from pathlib import Path
import re

FASTAPI_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Azure RAG Chatbot", layout="wide")

st.title("📘 Azure RAG Chatbot")


# ---------------------------------------------
# PDF VIEWER (Persists across Chat)
# ---------------------------------------------
def show_pdf(file_bytes):
    base64_pdf = base64.b64encode(file_bytes).decode("utf-8")
    pdf_display = f"""
        <iframe 
            src="data:application/pdf;base64,{base64_pdf}" 
            width="100%" height="800px">
        </iframe>
    """
    st.markdown(pdf_display, unsafe_allow_html=True)


# ---------------------------------------------
# Highlight text inside extracted chunk
# ---------------------------------------------
def highlight_text(text, query):
    """Highlight query words in the extracted chunk."""
    if not query:
        return text

    pattern = re.compile(re.escape(query), re.IGNORECASE)
    highlighted = pattern.sub(
        lambda m: f"<mark style='background-color: yellow'>{m.group(0)}</mark>",
        text
    )
    return highlighted


# ---------------------------------------------------
# 1️⃣ DOCUMENT UPLOAD
# ---------------------------------------------------
st.header("📄 Upload Document")

uploaded_file = st.file_uploader("Upload a PDF or DOCX", type=["pdf", "docx"])
index_name = st.text_input("Enter Index Name")

if st.button("Upload & Index"):

    if not uploaded_file:
        st.error("Upload a file first.")
        st.stop()

    if index_name.strip() == "":
        st.error("Enter index name.")
        st.stop()

    # Tell backend to create/switch index
    resp = requests.post(
        f"{FASTAPI_URL}/create-index",
        json={"index_name": index_name}
    )

    if resp.status_code != 200:
        st.error(resp.text)
        st.stop()

    # Upload file
    files = {"file": (uploaded_file.name, uploaded_file.read())}
    resp_upload = requests.post(f"{FASTAPI_URL}/upload", files=files)

    st.success("File processed & indexed successfully.")

    # Persist PDF for reuse
    st.session_state["pdf_bytes"] = uploaded_file.getvalue()


st.markdown("---")


# ---------------------------------------------------
# 2️⃣ ASK SECTION
# ---------------------------------------------------
st.header("❓ Ask a Question")

query = st.text_area("Type your question")
top_k = st.number_input("Top K", min_value=1, max_value=20, value=5)

if st.button("Get Answer"):

    if "pdf_bytes" not in st.session_state:
        st.error("Upload a PDF first.")
        st.stop()

    if not query.strip():
        st.error("Ask a valid question.")
        st.stop()

    payload = {
        "question": query,
        "top_k": top_k
    }

    resp = requests.post(f"{FASTAPI_URL}/ask", json=payload)
    out = resp.json()

    # --------------- PAGE LAYOUT ---------------
    col1, col2 = st.columns([1, 1])

    # ============ LEFT: PDF PREVIEW ============
    with col1:
        st.subheader("📄 Document Preview")
        show_pdf(st.session_state["pdf_bytes"])

    # ============ RIGHT: ANSWER + HIGHLIGHTS ============
    with col2:

        # LLM ANSWER
        st.subheader("🧠 LLM Answer")
        st.write(out.get("answer", ""))

        # Retrieved chunks
        st.subheader("📚 Relevant Pages")

        for c in out.get("chunks", []):
            st.markdown(
                f"### 📄 Page {c['page']}  |  🔍 Score: **{round(c['score'], 4)}**"
            )

            highlighted = highlight_text(c["content"], query)
            st.markdown(
                f"""
                <div style='background-color:#ffffcc;padding:10px;border-radius:5px;'>
                    {highlighted}
                </div>
                """,
                unsafe_allow_html=True
            )
            st.markdown("---")
