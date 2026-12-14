# 智能体驱动的个性化就业匹配与简历优化助手

> 基于 **CrewAI 多智能体 + DeepSeek 大模型 + 博查联网搜索** 打造的求职助手,帮助求职者精准解析岗位、匹配能力、优化简历,提升投递与面试成功率。

## ✨ 核心功能

| 功能 | 说明 |
|---|---|
| 📊 岗位解析与匹配打分 | 自动拆解 JD 要求,从技术/软技能/经验/学历/行业 5 个维度打分 |
| ✏️ 简历优化建议 | 给出修改前后对照、ATS 关键词、应突出的技能 |
| 🏢 公司调研(联网) | 通过博查搜索真实公司信息,避免大模型"脑补" |
| 📄 优化简历生成 | 自动生成一份 ATS 友好的 Markdown 简历 |
| 📑 求职报告 | 汇总匹配度、优化建议、面试准备、行动清单 |

## 🏗️ 系统架构

5 个 Agent 顺序协作(`Process.sequential`):

```
job_analyzer(岗位分析) ──► resume_analyzer(简历优化) ──► company_researcher(公司调研,博查联网)
                              │
                              ▼
              resume_writer(生成简历) ──► report_generator(生成报告)
```

## 🛠️ 技术栈

- [CrewAI](https://github.com/crewAIInc/crewAI) —— 多智能体编排框架
- **DeepSeek**(`deepseek-chat`)—— 大模型
- **博查 Bocha** —— 联网搜索(反幻觉)
- **Streamlit** —— 前端界面

## 🚀 快速开始

### 1. 安装依赖

```bash
uv sync              # 若使用 uv
# 或
pip install -e .     # 若使用 pip
```

### 2. 配置密钥

复制 `.env.example` 为 `.env`,填入:

```bash
DEEPSEEK_API_KEY=sk-xxx   # 在 https://platform.deepseek.com 获取
BOCHA_API_KEY=sk-xxx      # 在 https://open.bochaai.com 获取
```

### 3. 启动网站

```bash
python -m streamlit run app.py
```

浏览器自动打开,上传简历(支持 `.docx` / `.txt` / `.md`)+ 填写岗位 → 点「开始智能分析」即可。

> 也可以用命令行快速跑一次:`run_crew`(需先在 `main.py` 填入简历和岗位)。

## 📁 项目结构

```
resume-optimization-crew/
├── app.py                        # Streamlit 前端入口
├── pyproject.toml
└── src/resume_crew/
    ├── main.py                   # 命令行入口
    ├── crew.py                   # Agent / Crew 定义
    ├── models.py                 # 输出数据模型
    ├── config/
    │   ├── agents.yaml           # Agent 角色定义
    │   └── tasks.yaml            # 任务定义(含反幻觉约束)
    └── tools/
        └── bocha_search_tool.py  # 博查联网搜索工具
```

## ⚠️ 如何抑制大模型"幻觉"

本项目从两个层面减少幻觉:

1. **反幻觉约束**:任务提示词强制要求"只基于简历/岗位真实内容,严禁编造经历、成就、数字";缺失信息用 `[建议补充:...]` 提示,而非虚构。
2. **联网检索**:公司调研接入博查真实搜索(RAG 思想),用真实网页信息替代模型记忆。

## 📄 License

MIT
