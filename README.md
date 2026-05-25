# Smart Office Assistant

AI 驱动的智能办公助手，基于 Streamlit + LangChain + FAISS 构建。集成文档问答、文案生成、数据总结、文件解析四大功能模块。

## Architecture

```
User (Browser)
    |
    v
+------------------------------------------+
|            Streamlit Frontend            |
|  +--------+ +--------+ +-------+ +----+ |
|  | Doc Q&A| |Copywrit| | Data  | |File| |
|  |  Page  | |  Page  | |Summary| |Pars| |
|  +---+----+ +---+----+ +---+---+ +--+--+ |
|      |          |          |        |     |
|      v          v          v        v     |
|  +---------------------------+           |
|  |       Utils Layer         |           |
|  | +-----+ +------+ +----+  |           |
|  | | RAG | | LLM  | |File|  |           |
|  | |Engine| |Client| |Pars|  |           |
|  | +--+--+ +--+---+ +----+  |           |
|  |    |       |              |           |
|  +----|-------|--------------+           |
|       |       |                          |
|  +----v-------v-------------------+      |
|  |         FAISS VectorStore       |      |
|  +--------------------------------+      |
|                                           |
|  +--------------------------------+      |
|  |     OpenAI / Anthropic API     |      |
|  +--------------------------------+      |
+------------------------------------------+
```

## Features

### 1. Document Q&A (RAG)
- Upload PDF, Word, TXT, Markdown, PowerPoint
- Automatic text splitting and vectorization (FAISS)
- Similarity search with source attribution
- Conversational Q&A with context

### 2. AI Copywriter
- 8 copy types: product, social media, email, slogan, article, press release, event, resume
- Customizable tone, length, language
- Quick templates for common scenarios
- Download generated copy

### 3. Data Summary
- Upload CSV, Excel, JSON
- Automatic data profiling and statistics
- Interactive charts (Plotly): scatter, bar, line, histogram, box, pie, heatmap
- AI-powered data analysis and insights

### 4. File Parser
- Support 15+ file formats
- Content extraction and preview
- AI Summary, key points extraction, translation
- Download extracted content

## Project Structure

```
smart-office-assistant/
├── app.py                  # Main entry, home page
├── requirements.txt
├── .env.example
├── pages/
│   ├── 1_📄_文档问答.py     # Document Q&A page
│   ├── 2_✍️_文案生成.py     # Copywriting page
│   ├── 3_📊_数据总结.py     # Data Summary page
│   └── 4_📁_文件解析.py     # File Parser page
├── utils/
│   ├── llm.py              # LLM client (OpenAI)
│   ├── rag.py              # RAG engine (FAISS + LangChain)
│   ├── file_parser.py      # Multi-format file parser
│   └── data_analyzer.py    # Pandas data analysis
├── prompts/
│   └── templates.py        # System prompts
├── assets/
│   └── style.css           # Custom CSS styles
└── tests/
    └── test_utils.py       # Unit tests
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### 3. Run the App

```bash
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Frontend | Streamlit | Interactive web UI |
| LLM | OpenAI API | Text generation |
| RAG | LangChain + FAISS | Document retrieval + generation |
| Data | Pandas + Plotly | Data analysis + visualization |
| Parsing | PyPDF2, python-docx, python-pptx | Multi-format file parsing |

## Key Technical Decisions

### Why RAG for Document Q&A?
Instead of feeding the entire document into the LLM (token limit), RAG splits the document into chunks, stores them as vectors, and retrieves the most relevant chunks for each question. This allows handling arbitrarily large documents with constant token usage.

### Why FAISS?
FAISS is Facebook's similarity search library. It's fast, memory-efficient, and runs locally without external dependencies. For production at scale, consider migrating to a managed vector database (Pinecone, Weaviate).

### Why Streamlit?
Streamlit enables rapid prototyping of data applications with minimal frontend code. The multi-page architecture keeps each feature module clean and independent.

## Interview Talking Points

| Topic | Key Point |
|-------|-----------|
| RAG Pipeline | Document -> Split -> Embed -> VectorStore -> Retrieve -> Generate |
| Vector Search | FAISS IVF index for O(log n) similarity search |
| Text Splitting | RecursiveCharacterTextSplitter with Chinese-aware separators |
| Caching | Streamlit @st.cache_resource for LLM and vectorstore reuse |
| Error Handling | Graceful fallbacks for API failures and unsupported formats |

## License

MIT
