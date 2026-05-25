import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Document Q&A", page_icon="📄", layout="wide")


def load_css():
    css_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def init_session():
    if "rag_engine" not in st.session_state:
        from utils.rag import RAGEngine
        st.session_state.rag_engine = RAGEngine()
    if "qa_history" not in st.session_state:
        st.session_state.qa_history = []


def main():
    load_css()
    init_session()

    st.markdown("""
    <div style="text-align:center; padding:20px 0;">
        <h1 style="color:#1a1a2e;">📄 Document Q&A</h1>
        <p style="color:#666;">Upload documents and ask questions powered by RAG</p>
    </div>
    """, unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("### Document Upload")
        uploaded = st.file_uploader(
            "Upload Document",
            type=["pdf", "docx", "txt", "md", "pptx"],
            help="Supported: PDF, Word, TXT, Markdown, PowerPoint",
        )
        if uploaded:
            st.success(f"File loaded: {uploaded.name}")
            if st.button("Build Index", use_container_width=True):
                with st.spinner("Building vector index..."):
                    try:
                        from utils.file_parser import FileParser
                        text = FileParser.parse(uploaded)
                        rag = st.session_state.rag_engine
                        num_chunks = rag.build_index(text, source=uploaded.name)
                        st.success(f"Index built: {num_chunks} chunks")
                    except Exception as e:
                        st.error(f"Error: {e}")

        if st.session_state.rag_engine.has_index():
            st.markdown("---")
            st.markdown("### Index Status")
            st.success("Vector index ready")
            if st.button("Clear Index", use_container_width=True):
                st.session_state.rag_engine.clear()
                st.session_state.qa_history = []
                st.rerun()

    col_chat, col_source = st.columns([2, 1])

    with col_chat:
        st.markdown("### Chat")
        for role, content in st.session_state.qa_history:
            if role == "user":
                st.markdown(f"<div class='chat-user'>{content}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='chat-assistant'>{content}</div>", unsafe_allow_html=True)

        question = st.chat_input("Ask a question about your document...")
        if question:
            if not st.session_state.rag_engine.has_index():
                st.warning("Please upload a document and build index first.")
            else:
                st.session_state.qa_history.append(("user", question))
                with st.spinner("Thinking..."):
                    result = st.session_state.rag_engine.query(question)
                answer = result["answer"]
                st.session_state.qa_history.append(("assistant", answer))
                st.session_state.last_sources = result.get("sources", [])
                st.rerun()

    with col_source:
        st.markdown("### Sources")
        sources = st.session_state.get("last_sources", [])
        if sources:
            for i, src in enumerate(sources, 1):
                st.markdown(f"""
                <div class="source-box">
                    <strong>Source {i}</strong><br>
                    {src['content']}...
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Sources will appear here after you ask a question.")


if __name__ == "__main__":
    main()
