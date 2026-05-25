import os
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain.chains import RetrievalQA
from utils.llm import get_llm


class RAGEngine:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_api_base=os.getenv("OPENAI_BASE_URL"),
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", "。", ".", " ", ""],
        )
        self.vectorstore = None
        self.retriever = None

    def build_index(self, text: str, source: str = "document"):
        docs = [Document(page_content=text, metadata={"source": source})]
        chunks = self.text_splitter.split_documents(docs)
        if not chunks:
            raise ValueError("Document is empty after splitting")
        self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        self.retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 4},
        )
        return len(chunks)

    def query(self, question: str) -> dict:
        if not self.retriever:
            return {"answer": "Please upload a document first.", "sources": []}
        chain = RetrievalQA.from_chain_type(
            llm=get_llm(temperature=0),
            retriever=self.retriever,
            return_source_documents=True,
        )
        result = chain.invoke({"query": question})
        sources = []
        for doc in result.get("source_documents", []):
            sources.append({
                "content": doc.page_content[:200],
                "source": doc.metadata.get("source", ""),
            })
        return {"answer": result["result"], "sources": sources}

    def has_index(self) -> bool:
        return self.vectorstore is not None

    def clear(self):
        self.vectorstore = None
        self.retriever = None
