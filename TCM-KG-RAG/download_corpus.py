# -*- coding: utf-8 -*-
"""
下载典籍语料到 ./典籍语料/（若文件已存在则跳过）。
来源：GitHub 公开仓库 tuok123704/tcm-classics（整理自 xiaopangxia/TCM-Ancient-Books，
     700 余部公有领域中医古籍，UTF-8），通过 jsdelivr / GitHub raw 双通道下载。
运行：python download_corpus.py
"""
import os
from pathlib import Path

import requests

BASE = Path(__file__).resolve().parent
CORPUS = BASE / "典籍语料"
CORPUS.mkdir(exist_ok=True)

FILES = {
    "伤寒论.txt": ("原文/457-伤寒论.txt", "伤寒"),
    "金匮要略.txt": ("原文/499-金匮要略方论.txt", "金匮"),
}
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def fetch(name, remote, keyword):
    target = CORPUS / name
    if target.exists() and target.stat().st_size > 10000:
        print(f"[跳过] {name} 已存在（{target.stat().st_size} 字节）")
        return True
    from urllib.parse import quote
    enc = quote(remote)
    urls = [
        f"https://cdn.jsdelivr.net/gh/tuok123704/tcm-classics@main/{enc}",
        f"https://raw.githubusercontent.com/tuok123704/tcm-classics/main/{enc}",
    ]
    for url in urls:
        try:
            print("[下载]", url)
            r = requests.get(url, timeout=60, headers=HEADERS)
            r.raise_for_status()
            text = r.content.decode("utf-8")
            if keyword not in text or len(text) < 10000:
                print("  内容校验失败，尝试下一来源")
                continue
            target.write_text(text, encoding="utf-8")
            print(f"  成功：{name}，共 {len(text)} 字符")
            return True
        except Exception as e:
            print("  失败：", type(e).__name__, str(e)[:80])
    return False


def main():
    ok = True
    for name, (remote, kw) in FILES.items():
        ok = fetch(name, remote, kw) and ok
    if ok:
        print("\n全部语料就绪，下一步运行：python ingest_tcm.py")
    else:
        print("\n有语料未下载成功：请在浏览器打开 https://github.com/tuok123704/tcm-classics，"
              "进入 原文/ 目录，把 457-伤寒论.txt 和 499-金匮要略方论.txt 手动下载，"
              "重命名后放入 本目录/典籍语料/ 下（分别命名 伤寒论.txt、金匮要略.txt）。")


if __name__ == "__main__":
    main()
