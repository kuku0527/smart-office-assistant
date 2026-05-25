import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="File Parser", page_icon="📁", layout="wide")


def load_css():
    css_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def main():
    load_css()

    from utils.file_parser import FileParser
    from utils.llm import get_llm
    from prompts.templates import FILE_SUMMARY_SYSTEM
    from langchain_core.messages import SystemMessage, HumanMessage

    st.markdown("""
    <div style="text-align:center; padding:20px 0;">
        <h1 style="color:#1a1a2e;">📁 File Parser</h1>
        <p style="color:#666;">Parse and extract content from various file formats</p>
    </div>
    """, unsafe_allow_html=True)

    supported = FileParser.get_supported_extensions()
    st.markdown(f"**Supported formats:** {', '.join(supported)}")

    uploaded = st.file_uploader(
        "Upload File",
        type=[ext.lstrip(".") for ext in supported],
        help=f"Supported: {', '.join(supported)}",
    )

    if uploaded:
        try:
            content = FileParser.parse(uploaded)
        except Exception as e:
            st.error(f"Parse error: {e}")
            return

        st.session_state.parsed_content = content
        st.session_state.parsed_filename = uploaded.name

        col_preview, col_action = st.columns([2, 1])

        with col_preview:
            st.markdown(f"#### File: `{uploaded.name}`")
            st.markdown(f"**Characters:** {len(content):,}")
            st.markdown(f"**Lines:** {content.count(chr(10)):,}")

            st.markdown("#### Content Preview")
            preview_len = 3000
            if len(content) > preview_len:
                st.text_area("Content", content[:preview_len] + "\n\n... (truncated)", height=400)
            else:
                st.text_area("Content", content, height=400)

        with col_action:
            st.markdown("#### Actions")

            if st.button("AI Summary", use_container_width=True):
                with st.spinner("Summarizing..."):
                    llm = get_llm(temperature=0)
                    prompt = f"Please summarize the following file content:\n\n{content[:5000]}"
                    messages = [
                        SystemMessage(content=FILE_SUMMARY_SYSTEM),
                        HumanMessage(content=prompt),
                    ]
                    response = llm.invoke(messages)
                    st.session_state.file_summary = response.content

            if st.button("Extract Key Points", use_container_width=True):
                with st.spinner("Extracting..."):
                    llm = get_llm(temperature=0)
                    prompt = f"Extract the key points from this content as a bullet list:\n\n{content[:5000]}"
                    messages = [
                        SystemMessage(content=FILE_SUMMARY_SYSTEM),
                        HumanMessage(content=prompt),
                    ]
                    response = llm.invoke(messages)
                    st.session_state.file_keypoints = response.content

            if st.button("Translate to English", use_container_width=True):
                with st.spinner("Translating..."):
                    llm = get_llm(temperature=0)
                    prompt = f"Translate the following content to English:\n\n{content[:3000]}"
                    response = llm.invoke([HumanMessage(content=prompt)])
                    st.session_state.file_translation = response.content

            st.download_button(
                "Download as TXT",
                data=content,
                file_name=f"{uploaded.name}.txt",
                mime="text/plain",
                use_container_width=True,
            )

        st.markdown("---")

        if "file_summary" in st.session_state:
            st.markdown("#### AI Summary")
            st.markdown(st.session_state.file_summary)

        if "file_keypoints" in st.session_state:
            st.markdown("#### Key Points")
            st.markdown(st.session_state.file_keypoints)

        if "file_translation" in st.session_state:
            st.markdown("#### Translation")
            st.markdown(st.session_state.file_translation)

    else:
        st.markdown("""
        <div class="upload-zone">
            <h3>Upload a file to get started</h3>
            <p>Supports PDF, Word, PowerPoint, TXT, Markdown, code files and more</p>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
