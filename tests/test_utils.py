import pytest
import pandas as pd
from utils.data_analyzer import DataAnalyzer


def test_summary():
    df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    summary = DataAnalyzer.summary(df)
    assert summary["rows"] == 3
    assert summary["columns"] == 2
    assert "a" in summary["column_names"]
    assert "b" in summary["column_names"]


def test_to_markdown_summary():
    df = pd.DataFrame({"name": ["Alice", "Bob"], "score": [90, 85]})
    md = DataAnalyzer.to_markdown_summary(df)
    assert "数据概览" in md
    assert "Alice" in md


def test_file_parser_supported():
    from utils.file_parser import FileParser
    exts = FileParser.get_supported_extensions()
    assert ".pdf" in exts
    assert ".docx" in exts
    assert ".csv" in exts
