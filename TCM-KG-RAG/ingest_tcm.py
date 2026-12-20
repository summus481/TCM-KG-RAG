# -*- coding: utf-8 -*-
"""
构建中医药典籍向量库（db_tcm）。
语料：典籍语料/*.txt（伤寒论、金匮要略等公有领域白文）
运行：python ingest_tcm.py
"""
import os

from pathlib import Path

from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter



BASE = Path(__file__).resolve().parent
CORPUS_DIR = BASE / "典籍语料"
DB_DIR = str(BASE / "db_tcm")

BOOK_NAMES = {"伤寒论.txt": "伤寒论", "金匮要略.txt": "金匮要略"}


def clean_text(text: str) -> str:
    """轻量清洗：去掉多余空白与空段，保留原有语义单元。"""
    lines = []
    for line in text.splitlines():
        line = line.strip().replace("\u3000", "")
        if not line:
            continue
        # 跳过纯数字/纯英文行（网页残留）
        if not any("\u4e00" <= ch <= "\u9fff" for ch in line):
            continue
        lines.append(line)
    return "\n".join(lines)


def build_db():
    txts = sorted(CORPUS_DIR.glob("*.txt"))
    if not txts:
        print(f"❌ {CORPUS_DIR} 下没有 txt 语料，请先运行 python download_corpus.py")
        return
    for f in txts:
        print(f"📄 语料：{f.name}，{f.stat().st_size} 字节")

    if os.path.exists(DB_DIR):
        raise SystemExit("db_tcm 已存在。如需重建，请先停止应用并将旧目录移走备份。")

    embeddings = HuggingFaceBgeEmbeddings(
        model_name="BAAI/bge-small-zh-v1.5",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
        query_instruction="为这个句子生成表示以用于检索相关文章：",
    )

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    all_chunks = []
    for f in txts:
        book = BOOK_NAMES.get(f.name, f.stem)
        text = clean_text(f.read_text(encoding="utf-8"))
        docs = splitter.create_documents([text])
        for i, c in enumerate(docs):
            c.metadata = {"source": book, "page": i}   # page 即段落序号，用于溯源
            all_chunks.append(c)

    print(f"\n共 {len(all_chunks)} 个文本块，分批入库中...")
    vectordb = None
    BATCH = 64
    for i in range(0, len(all_chunks), BATCH):
        batch = all_chunks[i:i + BATCH]
        print(f"  入库进度：{i + len(batch)}/{len(all_chunks)}")
        if vectordb is None:
            vectordb = Chroma.from_documents(
                batch, embeddings, persist_directory=DB_DIR,
                collection_metadata={"hnsw:space": "cosine"})
        else:
            vectordb.add_documents(batch)

    print(f"✅ 中医药向量库构建完成：{os.path.abspath(DB_DIR)}")


if __name__ == "__main__":
    build_db()
