# 中医典籍知识助手

基于《伤寒论》和《金匮要略》的中医知识问答课程项目。用户可以查阅原文片段、按实体关系查询方剂，或在交互式图谱中查看相关知识。

| 功能 | 示例 | 返回内容 |
| --- | --- | --- |
| 典籍文献问答 | 小柴胡汤的组成和主治是什么？ | 语义检索命中的原文、书名及文本块序号 |
| 知识图谱问答 | 栀子豉汤由哪些中药组成？ | 与问题相关的实体及关系三元组 |
| 图谱可视化 | 选择桂枝汤 | 可缩放、拖动的全图或局部子图 |

两种问答模式独立运行。配置模型接口后，系统可依据当前模式的检索结果生成自然语言回答。未配置时仍可查看本地检索结果。项目用于课程学习与知识查证，模型回答需与原文核对，不可作为诊疗或处方依据。

## 快速开始

首次运行请按第 1～6 步操作。完成配置和数据构建后，**再次启动只需执行第 6 步**。

### 1. 安装依赖

建议使用 Python 3.10。下载并解压仓库后，进入能同时看到 `app_tcm.py` 和 `requirements.txt` 的文件夹，在这里打开 Windows PowerShell。后续命令都在此目录下执行。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

在 macOS 或 Linux 上，可用 `python3 -m venv .venv` 创建环境，并将下文的 `.\.venv\Scripts\python.exe` 替换为 `.venv/bin/python`。

### 2. 配置大语言模型 API

要让模型根据检索结果生成回答，请准备兼容 OpenAI 接口的服务地址、个人 API 密钥和模型名称。**如果只想查看本地检索结果和交互式图谱，可以跳过这一步。**

在 PowerShell 中复制配置模板并打开 `.env`。如果已有 `.env`，以下命令会保留现有配置。

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

在 macOS 或 Linux 上，首次配置可执行 `cp -n .env.example .env`，再用文本编辑器打开 `.env`。

在 `.env` 中找到以下三行，在等号后填写同一服务商提供的值，保存文件并关闭编辑器。

```dotenv
OPENAI_API_BASE=
OPENAI_API_KEY=
OPENAI_MODEL=
```

| 变量 | 填写内容 |
| --- | --- |
| `OPENAI_API_BASE` | 可信的 OpenAI 兼容服务基础地址，按服务商说明填写 |
| `OPENAI_API_KEY` | 使用者自己的 API 密钥 |
| `OPENAI_MODEL` | 该账号可调用的模型标识 |

系统环境变量优先于 `.env` 中的同名配置。应用运行期间修改文件后，可在问答页面侧栏点击“重新加载模型配置”。

> **请勿上传 `.env` 或将真实密钥写入 `.env.example`、源码和截图。** 使用模型时，问题与检索材料会发送给所选服务，文献问答还可能包含最近的对话。请勿输入可识别个人身份的病历信息。调用费用以服务商为准。

### 3. 下载典籍语料

```powershell
.\.venv\Scripts\python.exe download_corpus.py
```

脚本从 [tcm-classics](https://github.com/tuok123704/tcm-classics) 下载两部典籍。若已有可使用的 UTF-8 文本，可直接保存为 `典籍语料/伤寒论.txt` 和 `典籍语料/金匮要略.txt`，跳过下载命令。

### 4. 构建典籍向量知识库

```powershell
.\.venv\Scripts\python.exe ingest_tcm.py
```

首次运行需要联网下载 [BGE-small-zh-v1.5](https://huggingface.co/BAAI/bge-small-zh-v1.5) 嵌入模型。脚本将原文分成最长 500 字符的文本块，重叠参数为 50，在 CPU 上生成向量并写入本地 Chroma 数据库 `db_tcm/`。回答中的段号对应文本块序号，可能随语料版本变化。

已有向量库可直接复用。若需重建，请先关闭应用，将旧的 `db_tcm` 目录移走备份，再运行本步命令。

### 5. 构建中医药知识图谱

```powershell
.\.venv\Scripts\python.exe build_kg.py
```

脚本读取 `kg_data.py` 中的实体和关系，在 `kg_visual/` 中生成全图、局部子图和统计文件。可用浏览器直接打开 `kg_visual/kg_full.html` 查看全图。图谱查询逻辑见 `kg_query.py`。更新图谱数据后，请重新运行本步命令。

### 6. 启动问答系统

```powershell
.\.venv\Scripts\python.exe -m streamlit run app_tcm.py
```

浏览器通常会自动打开 [http://localhost:8501](http://localhost:8501)。若端口不同，请打开终端显示的 `Local URL`。

在左侧选择“文献问答（RAG）”，输入“小柴胡汤的组成和主治是什么？”即可查看检索结果。也可切换到“知识图谱问答”或“图谱可视化”。使用期间请保持终端开启，结束时在终端按 `Ctrl+C`。

## 项目范围

仓库提供应用源码、图谱数据及重建脚本。运行生成的向量库、交互式网页、下载的典籍文本及模型权重均未打包。外部文本、模型和依赖的使用条件请分别查看原项目。
