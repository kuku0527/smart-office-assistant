import os
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Data Summary", page_icon="📊", layout="wide")


def load_css():
    css_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def auto_chart(df: pd.DataFrame):
    numeric_cols = df.select_dtypes("number").columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    if len(numeric_cols) >= 2:
        fig = px.scatter(df, x=numeric_cols[0], y=numeric_cols[1], title=f"{numeric_cols[0]} vs {numeric_cols[1]}")
        st.plotly_chart(fig, use_container_width=True)

    if cat_cols and numeric_cols:
        agg = df.groupby(cat_cols[0])[numeric_cols[0]].mean().reset_index()
        fig = px.bar(agg, x=cat_cols[0], y=numeric_cols[0], title=f"Average {numeric_cols[0]} by {cat_cols[0]}")
        st.plotly_chart(fig, use_container_width=True)

    if len(numeric_cols) > 0:
        fig = px.histogram(df, x=numeric_cols[0], title=f"Distribution of {numeric_cols[0]}")
        st.plotly_chart(fig, use_container_width=True)

    if len(numeric_cols) >= 3:
        corr = df[numeric_cols].corr()
        fig = px.imshow(corr, text_auto=True, title="Correlation Matrix")
        st.plotly_chart(fig, use_container_width=True)


def main():
    load_css()

    from utils.data_analyzer import DataAnalyzer
    from utils.llm import get_llm
    from prompts.templates import DATA_ANALYST_SYSTEM
    from langchain_core.messages import SystemMessage, HumanMessage

    st.markdown("""
    <div style="text-align:center; padding:20px 0;">
        <h1 style="color:#1a1a2e;">📊 Data Summary</h1>
        <p style="color:#666;">Upload data files for automatic analysis and AI insights</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader("Upload Data File", type=["csv", "xlsx", "xls", "json"])

    if uploaded:
        try:
            df = DataAnalyzer.load_data(uploaded)
        except Exception as e:
            st.error(f"Failed to load data: {e}")
            return

        st.session_state.df = df

        tab_preview, tab_stats, tab_chart, tab_ai = st.tabs(
            ["Preview", "Statistics", "Charts", "AI Analysis"]
        )

        with tab_preview:
            st.dataframe(df, use_container_width=True, height=400)

        with tab_stats:
            summary = DataAnalyzer.summary(df)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Rows", summary["rows"])
            c2.metric("Columns", summary["columns"])
            c3.metric("Missing Values", sum(summary["missing"].values()))
            c4.metric("Numeric Columns", len(summary["numeric_stats"]))

            st.markdown("#### Column Details")
            col_info = []
            for col in df.columns:
                col_info.append({
                    "Column": col,
                    "Type": str(df[col].dtype),
                    "Non-Null": df[col].count(),
                    "Null": df[col].isnull().sum(),
                    "Unique": df[col].nunique(),
                })
            st.dataframe(pd.DataFrame(col_info), use_container_width=True)

            if summary["numeric_stats"]:
                st.markdown("#### Numeric Statistics")
                st.dataframe(pd.DataFrame(summary["numeric_stats"]), use_container_width=True)

        with tab_chart:
            st.markdown("#### Auto-generated Charts")
            auto_chart(df)

            st.markdown("#### Custom Chart")
            numeric_cols = df.select_dtypes("number").columns.tolist()
            all_cols = df.columns.tolist()

            chart_type = st.selectbox("Chart Type", ["Scatter", "Bar", "Line", "Histogram", "Box", "Pie"])
            x_col = st.selectbox("X Axis", all_cols, index=0)
            y_col = st.selectbox("Y Axis", numeric_cols, index=min(1, len(numeric_cols) - 1) if numeric_cols else 0)

            if st.button("Generate Chart"):
                if chart_type == "Scatter":
                    fig = px.scatter(df, x=x_col, y=y_col)
                elif chart_type == "Bar":
                    fig = px.bar(df, x=x_col, y=y_col)
                elif chart_type == "Line":
                    fig = px.line(df, x=x_col, y=y_col)
                elif chart_type == "Histogram":
                    fig = px.histogram(df, x=x_col)
                elif chart_type == "Box":
                    fig = px.box(df, y=y_col)
                elif chart_type == "Pie":
                    fig = px.pie(df, names=x_col, values=y_col)
                st.plotly_chart(fig, use_container_width=True)

        with tab_ai:
            st.markdown("#### AI Data Analysis")
            question = st.text_area(
                "Ask AI about this data",
                value="Please analyze this dataset and provide key insights, trends, and recommendations.",
            )
            if st.button("Analyze with AI", use_container_width=True):
                with st.spinner("Analyzing..."):
                    data_info = DataAnalyzer.to_markdown_summary(df)
                    prompt = f"Data Summary:\n{data_info}\n\nUser Question: {question}"
                    llm = get_llm(temperature=0)
                    messages = [
                        SystemMessage(content=DATA_ANALYST_SYSTEM),
                        HumanMessage(content=prompt),
                    ]
                    response = llm.invoke(messages)
                    st.markdown(response.content)

    else:
        st.info("Upload a CSV, Excel, or JSON file to start analysis.")


if __name__ == "__main__":
    main()
