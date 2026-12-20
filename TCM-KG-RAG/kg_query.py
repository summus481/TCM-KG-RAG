# -*- coding: utf-8 -*-
"""
知识图谱查询工具：加载、实体匹配、子图检索、三元组格式化。
供 build_kg.py（建图与可视化）和 app_tcm.py（图谱问答）共同使用。
"""
from collections import Counter, defaultdict
from pathlib import Path

import networkx as nx

from kg_data import (TRIPLES, ENTITY_TYPES, RELATION_TYPES,
                     T_DISEASE, T_SYNDROME, T_SYMPTOM, T_PULSE,
                     T_TREAT, T_FORMULA, T_HERB, T_CHAPTER)

BASE = Path(__file__).resolve().parent


def load_graph():
    """从三元组构建有向多重图，节点带 type 属性，边带 relation 属性。"""
    G = nx.MultiDiGraph()
    for h, ht, r, t, tt in TRIPLES:
        G.add_node(h, type=ht)
        G.add_node(t, type=tt)
        G.add_edge(h, t, relation=r)
    return G


def match_entities(question, G, max_n=8):
    """规则式实体匹配：按实体名长度倒序扫描问题文本，长词优先，避免子串误配。"""
    names = sorted(G.nodes, key=len, reverse=True)
    hits, used = [], ""
    for name in names:
        if len(name) < 2 and name not in ("药",):
            continue
        if name in question and name not in used and name not in hits:
            hits.append(name)
            used += name
        if len(hits) >= max_n:
            break
    return hits


def llm_extract_candidates(llm, question):
    """LLM 兜底：从问题中提取候选实体词（阶段一：语义解析，对应论文 NL→查询）。"""
    prompt = (
        "从用户问题中提取可能出现在中医药知识图谱中的实体词，"
        "类型包括：方剂名、中药名、证型名、病名、症状名。"
        "只输出顿号分隔的词列表，不要其他内容。"
        f"\n用户问题：{question}"
    )
    try:
        text = llm.invoke(prompt).content.strip()
        parts = [p for p in text.replace("、", "，").replace(",", "，").split("，") if p]
        return [p.strip() for p in parts][:10]
    except Exception:
        return []


def get_subgraph(G, entities, hops=2, max_nodes=80):
    """以命中实体为中心取 hops 跳邻域子图。"""
    seeds = set()
    UG = G.to_undirected()
    for e in entities:
        if e in G:
            seeds.add(e)
            for n in nx.ego_graph(UG, e, hops):
                seeds.add(n)
        if len(seeds) >= max_nodes:
            break
    return G.subgraph(list(seeds)[:max_nodes]).copy()


def subgraph_triples(S):
    """把子图转成可读三元组文本。"""
    lines = []
    for h, t, k in S.edges(keys=True):
        r = S.edges[h, t, k].get("relation", "")
        lines.append(f"{h}（{S.nodes[h]['type']}） --[{r}]--> {t}（{S.nodes[t]['type']}）")
    return lines


def kg_stats(G):
    node_types = Counter(d.get("type", "?") for _, d in G.nodes(data=True))
    rel_types = Counter(d.get("relation", "?") for _, _, d in G.edges(data=True))
    return {
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "node_types": dict(node_types),
        "relation_types": dict(rel_types),
    }


GRAPH = None


def get_graph():
    global GRAPH
    if GRAPH is None:
        GRAPH = load_graph()
    return GRAPH


if __name__ == "__main__":
    G = load_graph()
    st_ = kg_stats(G)
    print("节点：", st_["nodes"], " 边：", st_["edges"])
    print("实体类型：", st_["node_types"])
    print("关系类型：", st_["relation_types"])
    q = "小柴胡汤治疗什么证？"
    ents = match_entities(q, G)
    print("命中实体：", ents)
    S = get_subgraph(G, ents)
    print("子图三元组数：", S.number_of_edges())
