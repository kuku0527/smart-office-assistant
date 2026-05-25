import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Smart Office Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def main():
    load_css()

    st.markdown("""
    <div class="hero">
        <h1>Smart Office Assistant</h1>
        <p>AI-Powered Intelligent Office Solution | RAG + Agent + LLM</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>📄 Document Q&A</h3>
            <p>Upload documents and ask questions. Uses RAG (Retrieval-Augmented Generation)
            with FAISS vector store for accurate, context-aware answers.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card">
            <h3>📊 Data Summary</h3>
            <p>Upload CSV/Excel files for automatic data profiling, statistical analysis,
            and AI-powered insights generation.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>✍️ Copywriting</h3>
            <p>Generate professional copy for marketing, social media, emails, and more.
            Supports 8+ copywriting styles with customizable parameters.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card">
            <h3>📁 File Parser</h3>
            <p>Parse and extract content from PDF, Word, PowerPoint, and code files.
            Get instant summaries and key insights.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### Tech Stack")
    cols = st.columns(6)
    techs = ["Streamlit", "LangChain", "FAISS", "OpenAI", "Pandas", "RAG"]
    for col, tech in zip(cols, techs):
        col.markdown(f"<span class='tag'>{tech}</span>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(
        "<p style='text-align:center; color:#999; font-size:13px;'>"
        "Built with Streamlit + LangChain + FAISS | Smart Office Assistant v1.0</p>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
