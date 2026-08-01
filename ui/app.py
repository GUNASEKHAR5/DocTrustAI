import streamlit as st
import requests

st.set_page_config(page_title="DocuTrust AI", page_icon="🛡️", layout="wide")

st.title("🛡️ DocuTrust AI: Privacy & Redaction Engine")
st.markdown("Upload a document. Our local engine redacts signatures, faces, and text PII before querying Gemini.")

# API Endpoint of Backend
BACKEND_URL = "http://127.0.0.1:8000/api/v1/redact-and-query"

uploaded_file = st.file_uploader("Upload PDF Document", type=["pdf"])
user_prompt = st.text_input("Question for Gemini", value="Summarize the main clauses of this document.")

if st.button("Process & Query") and uploaded_file is not None:
    with st.spinner("Processing document through CV & NLP pipelines..."):
        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
        data = {"prompt": user_prompt}

        try:
            response = requests.post(BACKEND_URL, files=files, data=data)
            if response.status_code == 200:
                result = response.json()
                
                st.success("Document Successfully Redacted and Processed!")

                col1, col2 = st.columns(2)

                with col1:
                    st.subheader("📄 Sanitized Extracted Text")
                    st.text_area("PII Redacted Text", value=result["sanitized_text"], height=350)

                with col2:
                    st.subheader("🤖 Gemini Safe AI Response")
                    st.write(result["llm_response"])

            else:
                st.error(f"Backend Error: {response.text}")
        except Exception as e:
            st.error(f"Could not connect to FastAPI Backend. Is it running? Details: {e}")