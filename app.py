"""Streamlit interface for extracting structured metadata from uploaded PDFs."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

import streamlit as st

PDF_AGENT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PDF_AGENT_DIR / "src"))

from cv_to_json import parse_cv_pdf_to_metadata


def _configured_api_key() -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return api_key
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except (FileNotFoundError, KeyError):
        return ""


def _render_value(value: Any) -> None:
    if isinstance(value, dict):
        for key, nested_value in value.items():
            if nested_value is not None and nested_value != []:
                st.markdown(f"**{key.replace('_', ' ').title()}**")
                _render_value(nested_value)
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, (dict, list)):
                _render_value(item)
            else:
                st.markdown(f"- {item}")
    elif value is not None:
        st.write(value)


def _render_section(title: str, entries: list[dict[str, Any]]) -> None:
    with st.expander(f"{title} ({len(entries)})", expanded=False):
        if not entries:
            st.caption(f"No {title.lower()} found.")
        for index, entry in enumerate(entries, start=1):
            heading = (
                entry.get("name")
                or entry.get("label")
                or entry.get("category_name")
                or entry.get("role")
                or entry.get("degree")
                or entry.get("language")
                or entry.get("link_type")
                or f"{title[:-1] if title.endswith('s') else title} {index}"
            )
            st.markdown(f"#### {heading}")
            entry_data = entry
            if title == "Links":
                url = entry.get("url")
                if url is None:
                    st.write("URL: null (destination not readable)")
                else:
                    st.code(url, language=None)
                    if url.startswith(("https://", "http://")):
                        st.link_button(
                            f"Open {entry.get('label') or entry.get('link_type') or 'link'} ({index})",
                            url,
                        )
                entry_data = {
                    key: value for key, value in entry.items() if key != "url"
                }
            _render_value(entry_data)
            if index < len(entries):
                st.divider()


st.set_page_config(page_title="PDF Candidate Metadata", page_icon="📄", layout="wide")
st.title("PDF Candidate Metadata")
st.write("Upload a PDF resume to extract structured candidate information.")

with st.sidebar:
    st.header("Input")
    uploaded_pdf = st.file_uploader("Choose a PDF", type=["pdf"])
    configured_api_key = _configured_api_key()
    if configured_api_key:
        api_key = configured_api_key
        st.success("Gemini API key is configured.")
    else:
        api_key = st.text_input(
            "Gemini API key",
            type="password",
            help="Set GEMINI_API_KEY in the app environment or Streamlit secrets.",
        )

if st.button("Extract metadata", type="primary", disabled=uploaded_pdf is None):
    if not api_key:
        st.error("Set GEMINI_API_KEY or enter your Gemini API key to continue.")
    elif uploaded_pdf is not None:
        try:
            with st.spinner("Sending the PDF to Gemini and extracting metadata..."):
                result = parse_cv_pdf_to_metadata(uploaded_pdf.getvalue(), api_key)
            st.session_state["candidate_metadata"] = result.model_dump(
                mode="json",
                exclude_none=False,
            )
            st.success("PDF processed successfully.")
        except Exception as error:
            st.error(f"Could not process this PDF: {error}")

metadata = st.session_state.get("candidate_metadata")
if metadata:
    candidate = metadata.get("candidate", {})
    st.header(candidate.get("name") or "Candidate")

    contact = candidate.get("contact_info", {})
    contact_items = [
        f"{label}: {contact[key]}"
        for key, label in (
            ("email", "Email"),
            ("phone", "Phone"),
            ("location", "Location"),
        )
        if contact.get(key)
    ]
    if contact_items:
        st.caption("  |  ".join(contact_items))
    for field, label in (
        ("linkedin", "LinkedIn"),
        ("github", "GitHub"),
        ("portfolio", "Portfolio"),
    ):
        url = contact.get(field)
        if isinstance(url, str) and url.startswith(("https://", "http://")):
            st.link_button(label, url)

    st.subheader("Extracted JSON")
    with st.container(height=460, border=True):
        st.json(metadata, expanded=False)

    summary = candidate.get("professional_summary")
    if summary:
        st.subheader("Professional summary")
        st.write(summary)

    st.subheader("Candidate details")
    _render_section("Links", candidate.get("links", []))
    _render_section("Skills", candidate.get("skills", []))
    _render_section("Work experience", candidate.get("work_experience", []))
    _render_section("Volunteering", candidate.get("volunteering", []))
    _render_section(
        "Projects and competitions",
        candidate.get("projects_and_competitions", []),
    )
    _render_section("Education", candidate.get("education", []))
    _render_section("Certifications", candidate.get("certifications", []))
    _render_section("Languages", candidate.get("languages", []))

    with st.expander("Document metadata"):
        _render_value(metadata.get("document_metadata", {}))
