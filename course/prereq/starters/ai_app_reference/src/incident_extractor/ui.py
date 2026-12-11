"""Streamlit UI. Local:  make run-ui. The entry file streamlit_app.py (repo root) calls main()."""

import streamlit as st

from incident_extractor.extractor import extract
from incident_extractor.settings import get_settings


def main() -> None:
    settings = get_settings()
    st.set_page_config(page_title="Incident Extractor", page_icon="📋")
    st.title("Incident Extractor")

    if settings.app_password is not None:
        password = st.text_input("Password", type="password")
        if password != settings.app_password.get_secret_value():
            st.info("Enter the password to use the app.")
            st.stop()

    note = st.text_area("Shift note", height=180, max_chars=settings.max_note_chars)
    if st.button("Extract", disabled=not note.strip()):
        with st.spinner("Extracting..."):
            report = extract(note)
        st.json(report.model_dump())


if __name__ == "__main__":
    main()
