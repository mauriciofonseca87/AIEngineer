import re
from textwrap import dedent
import streamlit as st
from app.config import get_settings
from app.context.examples import ESTIMATION_EXAMPLES

# Variables
settings = get_settings()

def format_markup(examples: list[dict[str, str]]) -> str:
    """Format the estimation examples for Streamlit's Markdown renderer."""
    sections = []
    for example in examples:
        estimation = dedent(example["estimation"]).strip()
        title, _, details = estimation.partition("\n\n")
        # Separate consecutive metrics so Markdown renders them on their own lines.
        details = re.sub(r"(?m)(?<=\S)\n(?=\*\*)", "\n\n", details)
        summary = example["meeting_summary"].strip()
        section = f"{title}\n\n**Resumen de la reunión**\n\n{summary}\n\n{details}"
        sections.append(section.strip())

    return "\n\n---\n\n".join(sections)

st.title("Setup and Configuration")
primary = settings.LLM_MODEL
st.markdown(f"**Primary model:** `{primary}`")

provider = settings.LLM_PROVIDER
st.markdown(f"**Provider:** `{provider}`")

examples_text = format_markup(ESTIMATION_EXAMPLES)
st.markdown(examples_text)
