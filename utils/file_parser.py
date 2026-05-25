import os
import chardet
from pathlib import Path


class FileParser:
    SUPPORTED = {
        ".pdf", ".docx", ".pptx", ".txt", ".md",
        ".csv", ".xlsx", ".xls", ".json", ".py", ".java", ".js",
    }

    @staticmethod
    def parse(uploaded_file) -> str:
        name = uploaded_file.name
        ext = Path(name).suffix.lower()
        if ext not in FileParser.SUPPORTED:
            raise ValueError(f"Unsupported file type: {ext}")

        if ext == ".pdf":
            return FileParser._parse_pdf(uploaded_file)
        elif ext == ".docx":
            return FileParser._parse_docx(uploaded_file)
        elif ext == ".pptx":
            return FileParser._parse_pptx(uploaded_file)
        elif ext in (".csv", ".xlsx", ".xls"):
            return FileParser._parse_tabular(uploaded_file, ext)
        else:
            return FileParser._parse_text(uploaded_file)

    @staticmethod
    def _parse_pdf(f) -> str:
        from PyPDF2 import PdfReader
        reader = PdfReader(f)
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)

    @staticmethod
    def _parse_docx(f) -> str:
        from docx import Document
        doc = Document(f)
        return "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())

    @staticmethod
    def _parse_pptx(f) -> str:
        from pptx import Presentation
        prs = Presentation(f)
        texts = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if shape.has_text_frame:
                    texts.append(shape.text_frame.text)
        return "\n\n".join(texts)

    @staticmethod
    def _parse_tabular(f, ext: str) -> str:
        import pandas as pd
        if ext == ".csv":
            df = pd.read_csv(f)
        else:
            df = pd.read_excel(f)
        return df.to_string(index=False)

    @staticmethod
    def _parse_text(f) -> str:
        raw = f.read()
        detected = chardet.detect(raw)
        encoding = detected.get("encoding", "utf-8") or "utf-8"
        return raw.decode(encoding, errors="replace")

    @staticmethod
    def get_supported_extensions() -> list[str]:
        return sorted(FileParser.SUPPORTED)
