# 中医典籍知识助手

基于《伤寒论》和《金匮要略》的中医知识问答课程项目。用户可以查阅原文片段、按实体关系查询方剂，或在交互式图谱中查看相关知识。

| 功能 | 示例 | 返回内容 |
| --- | --- | --- |
| 典籍文献问答 | 小柴胡汤的组成和主治是什么？ | 语义检索命中的原文、书名及文本块序号 |
| 知识图谱问答 | 栀子豉汤由哪些中药组成？ | 与问题相关的实体及关系三元组 |
| 图谱可视化 | 选择桂枝汤 | 可缩放、拖动的全图或局部子图 |

两种问答模式独立运行。配置模型接口后，系统可依据当前模式的检索结果生成自然语言回答。未配置时仍可查看本地检索结果。项目用于课程学习与知识查证，模型回答需与原文核对，不可作为诊疗或处方依据。

## 快速开始

建议使用 Python 3.10 和独立虚拟环境。下载并解压仓库，在含 `app_tcm.py` 的目录中打开终端。以下为 Windows PowerShell 示例。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build_kg.py
.\.venv\Scripts\python.exe -m streamlit run app_tcm.py
```

启动后在侧栏选择“知识图谱问答”或“图谱可视化”。若只想浏览图谱，可直接用浏览器打开 `kg_visual/kg_full.html`。在 macOS 或 Linux 上，请将上述虚拟环境解释器路径换成 `.venv/bin/python`。

## 启用典籍检索

首次构建需要联网获取语料和嵌入模型。可先停止应用，再运行以下命令。

```powershell
.\.venv\Scripts\python.exe download_corpus.py
.\.venv\Scripts\python.exe ingest_tcm.py
.\.venv\Scripts\python.exe -m streamlit run app_tcm.py
```

- 下载脚本使用 [tcm-classics](https://github.com/tuok123704/tcm-classics) 的整理文本。也可自行准备有权使用的 UTF-8 文本，保存为 `典籍语料/伤寒论.txt` 和 `典籍语料/金匮要略.txt`，跳过下载步骤。
- 向量库按 500 字符分块，重叠参数为 50。系统使用 [BGE-small-zh-v1.5](https://huggingface.co/BAAI/bge-small-zh-v1.5) 在 CPU 上生成向量，存入本地 Chroma。回答中的段号对应分块序号，可能随语料版本发生变化。
- 向量库生成后可复用。若需重建，先关闭程序并将旧的 `db_tcm` 目录移走备份。
- 图谱数据在 `kg_data.py` 中，查询逻辑见 `kg_query.py`。更新数据后重新运行 `build_kg.py` 生成可视化页面。

## 启用大语言模型回答

在项目根目录运行 `Copy-Item .env.example .env`，用文本编辑器打开新建的 `.env`，填写同一服务商提供的三个值。如果已有配置，直接编辑即可。

| 变量 | 填写内容 |
| --- | --- |
| `OPENAI_API_BASE` | 可信的 OpenAI 兼容服务基础地址，按服务商说明填写 |
| `OPENAI_API_KEY` | 使用者自己的 API 密钥 |
| `OPENAI_MODEL` | 该账号可调用的模型标识 |

重新加载配置或重启应用。系统环境变量优先于文件配置。请勿将密钥写入源码、示例文件或截图。配置后，用户问题与相应的检索材料可能发送给所选模型服务，文献问答还可能包含最近的对话。请勿输入可识别个人身份的病历信息。调用费用以服务商为准。

## 项目范围

仓库提供应用源码、图谱数据及重建脚本。运行生成的向量库、交互式网页、下载的典籍文本及模型权重均未打包。外部文本、模型和依赖的使用条件请分别查看原项目。
