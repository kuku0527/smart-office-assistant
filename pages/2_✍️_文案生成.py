import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Copywriting", page_icon="✍️", layout="wide")


def load_css():
    css_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def main():
    load_css()

    from prompts.templates import COPYWRITER_SYSTEM, COPYWRITER_TYPES
    from utils.llm import get_llm
    from langchain_core.messages import SystemMessage, HumanMessage

    st.markdown("""
    <div style="text-align:center; padding:20px 0;">
        <h1 style="color:#1a1a2e;">✍️ AI Copywriter</h1>
        <p style="color:#666;">Professional copywriting powered by LLM</p>
    </div>
    """, unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("### Settings")
        copy_type = st.selectbox("Copy Type", list(COPYWRITER_TYPES.keys()))
        st.caption(COPYWRITER_TYPES[copy_type])

        tone = st.selectbox("Tone", ["Professional", "Casual", "Humorous", "Serious", "Friendly"])
        length = st.select_slider("Target Length", options=["Short (<200)", "Medium (200-500)", "Long (500-1000)", "Extra Long (1000+)"])
        language = st.selectbox("Language", ["Chinese", "English", "Japanese"])

    col_input, col_output = st.columns([1, 1])

    with col_input:
        st.markdown("### Requirements")
        product = st.text_input("Product / Topic", placeholder="e.g., Smart Office Assistant")
        audience = st.text_input("Target Audience", placeholder="e.g., Enterprise users, young professionals")
        key_points = st.text_area("Key Points", placeholder="Enter the key selling points, one per line...")
        extra = st.text_area("Additional Requirements", placeholder="Any specific requirements...")

        if st.button("Generate Copy", use_container_width=True, type="primary"):
            if not product:
                st.warning("Please enter a product/topic.")
            else:
                prompt = f"""
Copywriting Type: {copy_type}
Product/Topic: {product}
Target Audience: {audience}
Key Points: {key_points}
Tone: {tone}
Target Length: {length}
Language: {language}
Additional Requirements: {extra}

Please generate high-quality copy based on the above requirements.
"""
                with st.spinner("Generating..."):
                    llm = get_llm(temperature=0.8)
                    messages = [
                        SystemMessage(content=COPYWRITER_SYSTEM),
                        HumanMessage(content=prompt),
                    ]
                    response = llm.invoke(messages)
                    st.session_state.generated_copy = response.content

    with col_output:
        st.markdown("### Generated Copy")
        copy = st.session_state.get("generated_copy", "")
        if copy:
            st.markdown(copy)
            st.download_button(
                "Download Copy",
                data=copy,
                file_name="generated_copy.txt",
                mime="text/plain",
                use_container_width=True,
            )
        else:
            st.info("Fill in the requirements and click 'Generate Copy' to start.")

    st.markdown("---")
    st.markdown("### Quick Templates")
    cols = st.columns(4)
    templates = [
        ("Product Launch", "New product announcement", "Tech enthusiasts"),
        ("Social Post", "Trending topic engagement", "Young users"),
        ("Email Campaign", "Marketing email", "Existing customers"),
        ("Brand Story", "Company introduction", "Potential partners"),
    ]
    for col, (name, topic, audience) in zip(cols, templates):
        with col:
            if st.button(name, use_container_width=True):
                st.session_state["template_topic"] = topic
                st.session_state["template_audience"] = audience


if __name__ == "__main__":
    main()
