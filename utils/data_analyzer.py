import pandas as pd
from io import BytesIO, StringIO


class DataAnalyzer:
    @staticmethod
    def load_data(uploaded_file) -> pd.DataFrame:
        name = uploaded_file.name.lower()
        if name.endswith(".csv"):
            return pd.read_csv(uploaded_file)
        elif name.endswith((".xlsx", ".xls")):
            return pd.read_excel(uploaded_file)
        elif name.endswith(".json"):
            return pd.read_json(uploaded_file)
        raise ValueError(f"Unsupported data file: {name}")

    @staticmethod
    def summary(df: pd.DataFrame) -> dict:
        return {
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": list(df.columns),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "missing": df.isnull().sum().to_dict(),
            "numeric_stats": df.describe().to_dict() if len(df.select_dtypes("number").columns) > 0 else {},
            "sample": df.head(5).to_dict(orient="records"),
        }

    @staticmethod
    def to_markdown_summary(df: pd.DataFrame) -> str:
        info = DataAnalyzer.summary(df)
        lines = [
            f"## 数据概览",
            f"- 行数: {info['rows']}",
            f"- 列数: {info['columns']}",
            f"",
            f"### 列信息",
        ]
        for col, dtype in info["dtypes"].items():
            missing = info["missing"].get(col, 0)
            lines.append(f"| {col} | {dtype} | 缺失: {missing} |")

        if info["numeric_stats"]:
            lines.append("\n### 数值统计")
            stats_df = pd.DataFrame(info["numeric_stats"])
            lines.append(stats_df.to_markdown())

        lines.append("\n### 前5行数据")
        lines.append(df.head().to_markdown(index=False))
        return "\n".join(lines)
