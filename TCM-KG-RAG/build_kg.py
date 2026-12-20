# -*- coding: utf-8 -*-
"""
构建知识图谱可视化：
1. 全图 HTML（交互式，可拖拽缩放）
2. 以每个方剂为中心的邻域子图 HTML
3. kg_stats.json 统计信息（供报告与系统界面使用）
运行：python build_kg.py
"""
import json
from pathlib import Path

import networkx as nx
from pyvis.network import Network

from kg_query import load_graph, kg_stats
from kg_data import (FANGJI, T_DISEASE, T_SYNDROME, T_SYMPTOM, T_PULSE,
                     T_TREAT, T_FORMULA, T_HERB, T_CHAPTER)

BASE = Path(__file__).resolve().parent
OUT = BASE / "kg_visual"
OUT.mkdir(exist_ok=True)

# 实体类型配色（参照参考论文图4-图7的配色习惯）
COLORS = {
    T_DISEASE: "#e74c3c",   # 红
    T_SYNDROME: "#9b59b6",  # 紫红
    T_SYMPTOM: "#e67e22",   # 橙
    T_PULSE: "#3498db",     # 蓝
    T_TREAT: "#27ae60",     # 绿
    T_FORMULA: "#2c3e50",   # 深灰蓝
    T_HERB: "#8e44ad",      # 紫
    T_CHAPTER: "#7f8c8d",   # 灰
}
TYPE_ORDER = [T_DISEASE, T_SYNDROME, T_SYMPTOM, T_PULSE, T_TREAT, T_FORMULA, T_HERB, T_CHAPTER]


def add_subgraph(net: Network, S: nx.MultiDiGraph):
    for n, d in S.nodes(data=True):
        t = d.get("type", "?")
        net.add_node(n, label=n, color=COLORS.get(t, "#95a5a6"),
                     title=f"{n}｜类型：{t}")
    for h, t_, k in S.edges(keys=True):
        r = S.edges[h, t_, k].get("relation", "")
        net.add_edge(h, t_, label=r, font={"size": 10, "color": "#888"})


def render_focus(G, focus, hops, fname, title):
    import networkx as nx_
    nodes = {focus}
    cur = {focus}
    for _ in range(hops):
        nxt = set()
        for n in cur:
            nxt |= set(G.predecessors(n)) | set(G.successors(n))
        nodes |= nxt
        cur = nxt
        if len(nodes) > 120:
            break
    S = G.subgraph(list(nodes)[:120]).copy()
    net = Network(height="700px", width="100%", directed=True, cdn_resources="in_line")
    net.heading = title
    add_subgraph(net, S)
    (OUT / fname).write_text(net.generate_html(), encoding="utf-8")
    return S


def main():
    G = load_graph()
    stats = kg_stats(G)
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    # 全图
    net = Network(height="800px", width="100%", directed=True, cdn_resources="in_line")
    net.heading = "中医药知识图谱（伤寒论·金匮要略）—— 全图"
    add_subgraph(net, G)
    (OUT / "kg_full.html").write_text(net.generate_html(), encoding="utf-8")
    print("已生成全图：kg_visual/kg_full.html")

    # 每个方剂的 2 跳邻域子图
    for f in FANGJI:
        render_focus(G, f["name"], 2, f"focus_{f['name']}.html",
                     f"「{f['name']}」知识图谱子图（病-证-治-方-药）")
    # 几个代表性证型子图
    for syn in ["太阳中风证", "阳明腑实证", "少阴寒化证"]:
        render_focus(G, syn, 2, f"focus_{syn}.html", f"「{syn}」知识图谱子图")

    (OUT / "kg_stats.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print("统计信息：kg_visual/kg_stats.json")


if __name__ == "__main__":
    main()
