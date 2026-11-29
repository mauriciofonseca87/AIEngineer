from app.config import get_settings
import streamlit as st
import httpx
from collections.abc import Iterator


# Variables
settings = get_settings()
API_BASE_URL = settings.ESTIMATOR_API_BASE_URL
STREAM_ENDPOINT = f"{API_BASE_URL.rstrip('/')}/api/v1/estimate_stream"

# Title
st.title("ChatGPT-like clone")


def stream_estimation(transcription: str) -> Iterator[str]:
    """Yield the estimator's plain-text response as it arrives."""
    with httpx.stream(
        "POST",
        STREAM_ENDPOINT,
        json={"transcription": transcription},
        timeout=httpx.Timeout(120.0, connect=10.0),
        headers={"Accept": "text/plain"},
    ) as response:
        response.raise_for_status()
        yield from response.iter_text()

if "openai_model" not in st.session_state:
    st.session_state["openai_model"] = settings.LLM_MODEL

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Paste your meeting transcription here..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""
        try:
            for chunk in stream_estimation(prompt):
                full_response += chunk
                placeholder.markdown(full_response + "▍")
            if full_response.strip():
                placeholder.markdown(full_response)
            else:
                full_response = "The estimator returned an empty response."
                placeholder.warning(full_response)
        except httpx.HTTPError as exc:
            full_response = f"Could not reach the estimator at `{STREAM_ENDPOINT}`: {exc}"
            placeholder.error(full_response)
        response = full_response
    st.session_state.messages.append({"role": "assistant", "content": response})



with st.sidebar:
    st.header("Service")
    st.code(STREAM_ENDPOINT, language="text")
    primary = settings.LLM_MODEL
    st.markdown(f"**Primary model:** `{primary}`")
    if st.button("Clear chat history"):
        st.session_state.messages = []
        st.rerun()
