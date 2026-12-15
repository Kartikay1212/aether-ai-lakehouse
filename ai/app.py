import streamlit as st
from ai.agent import answer, ollama_model

st.title("AETHER | Data intelligence")
st.caption("Synthetic local lakehouse — read-only analytics")
question=st.text_input("Ask about revenue, data quality, quarantine or recovery")
use_model=st.checkbox("Summarize with local Ollama (experimental)")
if st.button("Ask") and question:
    try:
        result=answer(question,"aether.db",ollama_model if use_model else None)
        st.write(result["answer"])
        st.json(result["evidence"])
    except Exception as exc:
        st.error(f"Request failed: {type(exc).__name__}. Check local database and model setup.")
