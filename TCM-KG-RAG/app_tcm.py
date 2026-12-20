# -*- coding: utf-8 -*-
"""
中医典籍知识助手：文献问答（RAG）+ 知识图谱问答 + 图谱可视化
运行：python -m streamlit run app_tcm.py
"""
import os

from pathlib import Path

import httpx
import openai
import streamlit as st
from dotenv import dotenv_values
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

import streamlit.components.v1 as components

from kg_query import (get_graph, match_entities, get_subgraph, subgraph_triples,
                      kg_stats, llm_extract_candidates)

# ================= API 配置说明 =================
# 使用前请在当前项目根目录下创建 .env 文件，并配置以下环境变量：
# OPENAI_API_KEY：用户自己的大语言模型 API Key
# OPENAI_API_BASE：用户自己的 API 接口地址
# OPENAI_MODEL：使用 API 平台支持的模型名称
# 本项目支持兼容 OpenAI API 格式的大语言模型服务。
# 请勿将包含个人密钥的 .env 文件上传至公共仓库。
# ===============================================
BASE = Path(__file__).resolve().parent
config = dotenv_values(BASE / ".env")
api_base = os.getenv("OPENAI_API_BASE") or config.get("OPENAI_API_BASE") or ""
api_key = os.getenv("OPENAI_API_KEY") or config.get("OPENAI_API_KEY") or ""
model = os.getenv("OPENAI_MODEL") or config.get("OPENAI_MODEL") or ""
CORPUS_DIR = BASE / "典籍语料"
DB_DIR = str(BASE / "db_tcm")
KG_VISUAL = BASE / "kg_visual"

BOOK_COUNT = len(list(CORPUS_DIR.glob("*.txt")))

PERSONA = (
    "你是【仲景小助手】，一位严谨的中医典籍知识助手，基于《伤寒论》《金匮要略》等典籍知识库回答问题。规则：\n"
    "1. 语气专业、平实，不卖萌；讲解分点、条理清晰\n"
    "2. 回答仅依据给出的典籍片段，不引用片段之外的知识展开讲解\n"
    "3. 引用时在句末附【出处：书名 第x段】，只能使用片段里真实出现的出处标记\n"
    "4. 片段与问题无关就当没看见，正常对话，不附出处\n"
    "5. 涉及具体用药剂量、煎服法时，提醒用户咨询执业中医师，不得直接给出个体化处方建议\n"
)

SAFETY_RULES = (
    "\n\n【铁律——优先级高于一切】\n"
    "1. 典籍片段为“（知识库中未找到与问题相关的典籍片段）”时："
    "必须承认不知道，不得展开讲解该问题的任何具体知识（哪怕你其实知道），"
    "只建议用户换个问法或查阅资料，绝不出现任何【出处：…】字样\n"
    "2. 出处只能来自片段里真实出现的【来自：书名 第x段】，一个字都不许改，"
    "想不起来的出处宁可不写，编造出处是最严重的错误\n"
)

KG_SYSTEM = (
    "你是中医知识图谱问答专家。回答只能基于给出的图谱三元组：\n"
    "1. 三元组信息足以回答时，用通俗、分点的自然语言回答，并说明你用到了哪些实体\n"
    "2. 三元组不足以回答时，明确说明“知识图谱未收录该内容”，不要编造\n"
    "3. 末尾附【图谱依据：实体A、实体B、…】\n"
    "4. 涉及具体用药时提醒咨询执业中医师\n"
)

st.set_page_config(page_title="中医典籍知识助手", page_icon="🌿")
st.title("🌿 中医典籍知识助手")

if BOOK_COUNT == 0:
    st.warning("⚠️ 典籍语料目录为空，请先运行 `python download_corpus.py`，再运行 `python ingest_tcm.py` 构建向量库")
else:
    st.caption(f"基于《伤寒论》《金匮要略》等 {BOOK_COUNT} 部典籍（公有领域白文）+ 仲景方知识图谱 · 回答附出处，可溯源")

mode = st.sidebar.radio("功能模式", ["📖 文献问答（RAG）", "🕸️ 知识图谱问答", "🗺️ 图谱可视化"])

# ============ 模型与索引加载 ============
@st.cache_resource
def load_llm(base_url, api_key, model):
    return ChatOpenAI(
        model=model, temperature=0.2, api_key=api_key, base_url=base_url,
        timeout=httpx.Timeout(60.0, connect=4.0), max_retries=1,
        streaming=True,
    )

def generate(prompt, inputs):
    if llm is None:
        return None
    try:
        content = (prompt | llm).invoke(inputs).content
        if content:
            return content
        st.warning("模型未返回正文，请稍后重试。")
    except (openai.APITimeoutError, httpx.TimeoutException):
        st.warning("模型响应超时，请稍后重试。")
    except (openai.APIConnectionError, httpx.RequestError):
        st.warning("模型连接中断，请检查接口服务。恢复后重新提问即可。")
    except openai.APIStatusError as exc:
        hint = {401: "请检查密钥和账号状态", 403: "请检查模型权限",
                404: "请检查接口地址和模型名称", 429: "请检查额度或稍后重试"}
        st.warning(f"模型接口返回 {exc.status_code}，{hint.get(exc.status_code, '请检查接口服务或模型配置')}。")
    except openai.APIError:
        st.warning("模型服务返回异常，请检查接口服务状态。")
    return None

@st.cache_resource
def load_db():
    embeddings = HuggingFaceBgeEmbeddings(
        model_name="BAAI/bge-small-zh-v1.5",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
        query_instruction="为这个句子生成表示以用于检索相关文章：",
    )
    return Chroma(persist_directory=DB_DIR, embedding_function=embeddings)

@st.cache_resource
def load_kg():
    return get_graph()

llm = None
if mode != "🗺️ 图谱可视化":
    st.sidebar.button("重新加载模型配置")
    if not all((api_base, api_key, model)):
        st.sidebar.warning("请在 .env 配置 OPENAI_API_BASE、OPENAI_API_KEY 和 OPENAI_MODEL。当前仅检索本地资料。")
    else:
        llm = load_llm(api_base, api_key, model)

# ============ 模式一：文献问答（RAG） ============
if mode == "📖 文献问答（RAG）":
    if not (BASE / "db_tcm" / "chroma.sqlite3").is_file():
        st.info("请先执行 python download_corpus.py 和 python ingest_tcm.py 构建向量库。也可在左侧切换至知识图谱问答。")
        st.stop()
    db = load_db()
    prompt = ChatPromptTemplate.from_messages([
        ("system", PERSONA + SAFETY_RULES),
        MessagesPlaceholder("history"),
        ("human", "典籍片段：\n{context}\n\n问题：{question}"),
    ])

    if "messages" not in st.session_state:
        st.session_state.messages = []
    for m in st.session_state.messages:
        st.chat_message(m["role"]).write(m["content"])

    question = st.chat_input("例如：小柴胡汤的组成和主治是什么？")

    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        st.chat_message("user").write(question)

        with st.chat_message("assistant"):
            # 检索（带相关性门槛）
            docs, context = [], ""
            with st.spinner("检索典籍中..."):
                results = db.similarity_search_with_relevance_scores(question, k=5)
                docs = [d for d, s in results if s >= 0.4]
            if docs:
                context = "\n\n".join(
                    f"【来自：{d.metadata['source']} 第{d.metadata.get('page', 0) + 1}段】\n{d.page_content}"
                    for d in docs)
            else:
                context = "（知识库中未找到与问题相关的典籍片段，请如实告知用户，不要编造）"

            history = []
            previous = [m for m in st.session_state.messages[:-1] if not m.get("local_only")]
            for m in previous[-6:]:
                if m["role"] == "user":
                    history.append(HumanMessage(content=m["content"]))
                else:
                    history.append(AIMessage(content=m["content"]))

            reply = generate(prompt, {"context": context, "question": question, "history": history})
            local_only = not reply
            if local_only:
                st.session_state.messages[-1]["local_only"] = True
                excerpts = [f"**《{d.metadata['source']}》第 {d.metadata.get('page', 0)+1} 段**  \n"
                            + d.page_content[:220] + ("…" if len(d.page_content) > 220 else "")
                            for d in docs[:2]]
                reply = "本次仅展示本地检索结果，未生成模型回答。\n\n" + (
                    "\n\n".join(excerpts) or "未找到相关典籍片段。")
            st.write(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply, "local_only": local_only})

            if docs:
                with st.expander("🔍 检索到的典籍片段（附原文位置）"):
                    seen = set()
                    for d in docs:
                        name = d.metadata["source"]
                        page = d.metadata.get("page", 0) + 1
                        if (name, page) in seen:
                            continue
                        seen.add((name, page))
                        st.markdown(f"**📜 {name}（第 {page} 段）**")
                        st.text(d.page_content)

# ============ 模式二：知识图谱问答 ============
elif mode == "🕸️ 知识图谱问答":
    G = load_kg()
    stats = kg_stats(G)
    c1, c2, c3 = st.columns(3)
    c1.metric("图谱节点", stats["nodes"])
    c2.metric("图谱关系", stats["edges"])
    c3.metric("实体类型", len(stats["node_types"]))

    if "kg_messages" not in st.session_state:
        st.session_state.kg_messages = []
    for m in st.session_state.kg_messages:
        st.chat_message(m["role"]).write(m["content"])

    question = st.chat_input("例如：桂枝汤由哪些中药组成？太阳腑实证用什么方治疗？")

    if question:
        st.session_state.kg_messages.append({"role": "user", "content": question})
        st.chat_message("user").write(question)

        with st.chat_message("assistant"):
            # 阶段一：语义解析（规则匹配 + LLM 兜底）
            ents = match_entities(question, G)
            if not ents and llm is not None:
                ents = [e for e in llm_extract_candidates(llm, question) if e in G]
            if not ents:
                reply = ("知识图谱中未检索到与该问题相关的实体。"
                         "图谱目前收录仲景方 34 首（药物组成、主治证型、治法治则、出自篇章），"
                         "可尝试询问具体的方剂、中药或证型。")
                st.write(reply)
                st.session_state.kg_messages.append({"role": "assistant", "content": reply})
            else:
                # 阶段二：图谱检索（子图）
                S = get_subgraph(G, ents, hops=2)
                triples = subgraph_triples(S)
                # 阶段三：Graph→NL
                with st.spinner("图谱检索与回答生成中..."):
                    kg_prompt = ChatPromptTemplate.from_messages([
                        ("system", KG_SYSTEM),
                        ("human", "图谱检索到的三元组：\n{triples}\n\n用户问题：{question}"),
                    ])
                    reply = generate(kg_prompt, {"triples": "\n".join(triples[:60]), "question": question})
                if not reply:
                    direct = [f"- {h} · {r} · {t}" for h, t, r in G.edges(data="relation")
                              if h in ents or t in ents]
                    reply = "本次仅展示本地图谱中的直接关联，未生成模型回答。\n\n" + (
                        "\n".join(direct[:20]) or "未找到直接关联。")
                st.write(reply)
                st.session_state.kg_messages.append({"role": "assistant", "content": reply})

                with st.expander(f"🕸️ 检索到的图谱子图（命中实体：{'、'.join(ents[:6])}，共 {len(triples)} 条三元组）"):
                    for line in triples[:40]:
                        st.code(line, language=None)

# ============ 模式三：图谱可视化 ============
else:
    G = load_kg()
    st.caption("交互式知识图谱：可拖拽节点、缩放、悬停查看类型；节点颜色对应实体类型")
    options = ["全图"] + sorted(p.stem.replace("focus_", "") for p in KG_VISUAL.glob("focus_*.html"))
    focus = st.selectbox("选择关注实体（方剂 / 证型）", options)
    html_path = KG_VISUAL / ("kg_full.html" if focus == "全图" else f"focus_{focus}.html")
    if html_path.exists():
        components.html(html_path.read_text(encoding="utf-8"), height=720, scrolling=False)
    else:
        st.info("请先运行 `python build_kg.py` 生成图谱可视化文件")
