# -*- coding: utf-8 -*-
"""智能体驱动的个性化就业匹配与简历优化助手 —— Streamlit 前端"""
import os
import io
import re
import html
import json
import sys
import zipfile
from pathlib import Path

# 让 .env、output/ 等相对路径都指向项目根目录
PROJECT_ROOT = Path(__file__).parent.resolve()
os.chdir(PROJECT_ROOT)

# 保证 src/resume_crew 可被导入(即使 editable 安装失效也能跑)
SRC = PROJECT_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import streamlit as st
from resume_crew.crew import ResumeCrew

OUTPUT_DIR = PROJECT_ROOT / "output"

st.set_page_config(page_title="智能求职助手", page_icon="🎯", layout="wide")


# ---------- 工具函数 ----------
def extract_docx_text(data: bytes) -> str:
    """从 .docx 字节中提取纯文本"""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
    except Exception:
        return ""
    lines = []
    for para in xml.split("</w:p>"):
        texts = re.findall(r"<w:t(?: [^>]*)?>(.*?)</w:t>", para, re.S)
        line = html.unescape("".join(texts))
        if line.strip():
            lines.append(line)
    return "\n".join(lines)


def read_json(path: Path):
    if path.exists():
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None
    return None


def read_text(path: Path) -> str:
    if path.exists():
        try:
            return path.read_text(encoding="utf-8")
        except Exception:
            return ""
    return ""


def parse_resume_file(uploaded) -> str:
    """根据文件名后缀解析上传的简历文件"""
    data = uploaded.getvalue()
    name = uploaded.name.lower()
    if name.endswith(".docx"):
        return extract_docx_text(data)
    # txt / md 等文本文件
    for enc in ("utf-8", "gbk"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="ignore")


def run_analysis(resume_text: str, job_title: str, company_name: str, job_desc: str):
    inputs = {
        "company_name": company_name,
        "job_title": job_title,
        "resume": resume_text,
        "job_description": job_desc,
    }
    ResumeCrew().crew().kickoff(inputs=inputs)


# ---------- 页面标题 ----------
st.title("🎯 智能体驱动的个性化就业匹配与简历优化助手")
st.caption("CrewAI 多智能体 × DeepSeek 大模型 · 岗位解析 → 能力匹配 → 简历优化 → 求职报告")

with st.expander("📖 使用说明（录视频可展开讲解）", expanded=False):
    st.markdown(
        """
1. 左侧粘贴你的简历，或上传 `.docx` / `.txt` / `.md` 文件；
2. 右侧填写目标岗位名称、公司和岗位描述（JD）；
3. 点击「🚀 开始智能分析」，等待 1~3 分钟；
4. 下方自动生成：匹配度打分、简历优化建议、优化后简历、公司调研、求职报告。
"""
    )

st.divider()

# ---------- 输入区 ----------
col1, col2 = st.columns(2, gap="large")

with col1:
    st.subheader("📄 你的简历")
    resume_text = st.text_area(
        "粘贴简历内容",
        height=300,
        placeholder="例如：\n姓名：赵宇阳  学校：天津科技大学  专业：计算机科学与技术\n技能：Python / C++ / PyTorch / OpenCV / Linux ...\n项目/实习经历 ...",
    )
    resume_file = st.file_uploader("或上传简历文件（支持 docx / txt / md）", type=["docx", "txt", "md"])

with col2:
    st.subheader("🎯 目标岗位")
    job_title = st.text_input("岗位名称", value="大模型算法实习生（NLP方向）")
    company_name = st.text_input("公司名称", value="百度昆仑芯")
    job_desc = st.text_area(
        "岗位描述（JD）",
        height=230,
        value="""【岗位名称】大模型算法实习生（NLP方向）
【公司】百度昆仑芯
【工作地点】北京
【实习时长】每周至少4天，连续3个月以上

【岗位职责】
1. 参与大模型后训练流程，包括 SFT（监督微调）、RM（奖励模型）、RLHF/DPO 等阶段的算法研发与数据处理；
2. 负责训练数据的清洗、合成与质量评估，构建高质量指令数据；
3. 参与 RAG（检索增强生成）、Agent 等大模型应用的开发与评测；
4. 跟进前沿大模型技术（多模态、长上下文等），复现论文并转化为业务能力；
5. 编写技术文档，参与算法效果评测与迭代优化。

【任职要求】
1. 计算机、人工智能、数学、自动化等相关专业本科及以上在读；
2. 熟练掌握 Python，了解 C++，具备良好的编程能力；
3. 了解 PyTorch/TensorFlow 等深度学习框架，理解 Transformer 架构与主流大模型原理；
4. 熟悉 Linux 开发环境，掌握常用命令；
5. 对 NLP、大模型方向有强烈兴趣，具备自主学习和动手实践能力；
6. 有 RAG、微调、Agent 相关项目经验者优先；有论文或竞赛经历者加分。""",
        placeholder="岗位职责 + 任职要求 ...",
    )

# ---------- 开始按钮 ----------
if st.button("🚀 开始智能分析", type="primary", use_container_width=True):
    # 优先用上传文件，其次用粘贴内容
    if resume_file is not None:
        resume_text = parse_resume_file(resume_file)

    if not resume_text.strip():
        st.error("请先粘贴或上传你的简历。")
    elif not job_desc.strip():
        st.error("请填写目标岗位描述（JD）。")
    else:
        try:
            with st.spinner("🤖 智能体正在工作：解析岗位 → 匹配打分 → 优化简历 → 生成报告 ……（约 1~3 分钟，请耐心等待）"):
                run_analysis(resume_text, job_title, company_name, job_desc)
            st.session_state["ran"] = True
            st.success("✅ 分析完成！结果见下方。")
        except Exception as e:
            st.session_state["ran"] = False
            st.error(f"运行出错：{e}")

# ---------- 结果展示 ----------
if st.session_state.get("ran"):
    job_analysis = read_json(OUTPUT_DIR / "job_analysis.json")
    optimization = read_json(OUTPUT_DIR / "resume_optimization.json")
    company = read_json(OUTPUT_DIR / "company_research.json")
    optimized_resume = read_text(OUTPUT_DIR / "optimized_resume.md")
    final_report = read_text(OUTPUT_DIR / "final_report.md")

    tabs = st.tabs(["📊 匹配度", "✏️ 优化建议", "📄 优化后简历", "🏢 公司调研", "📑 求职报告"])

    # --- Tab 1: 匹配度 ---
    with tabs[0]:
        ms = (job_analysis or {}).get("match_score")
        if ms:
            overall = float(ms.get("overall_match", 0))
            st.metric("综合匹配度", f"{overall*100:.0f}%")
            st.write("")
            dims = [
                ("技术技能", ms.get("technical_skills_match", 0)),
                ("软技能", ms.get("soft_skills_match", 0)),
                ("经验", ms.get("experience_match", 0)),
                ("学历", ms.get("education_match", 0)),
                ("行业", ms.get("industry_match", 0)),
            ]
            for name, val in dims:
                v = max(0.0, min(float(val or 0), 1.0))
                st.markdown(f"**{name}**")
                st.progress(v, text=f"{v*100:.0f}%")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("#### ✅ 优势")
                for s in ms.get("strengths", []):
                    st.markdown(f"- {s}")
            with c2:
                st.markdown("#### ⚠️ 短板")
                for g in ms.get("gaps", []):
                    st.markdown(f"- {g}")
        else:
            st.info("未找到匹配度数据。")

    # --- Tab 2: 优化建议 ---
    with tabs[1]:
        if optimization:
            st.markdown("#### 内容修改建议")
            for item in optimization.get("content_suggestions", []):
                with st.expander(f"📌 {item.get('section', '建议')}"):
                    st.markdown(f"**修改前**：{item.get('before', '')}")
                    st.markdown(f"**修改后**：{item.get('after', '')}")
                    st.markdown(f"*理由*：{item.get('rationale', '')}")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("#### 应突出的技能")
                for s in optimization.get("skills_to_highlight", []):
                    st.markdown(f"- {s}")
                st.markdown("#### 建议补充的成就")
                for a in optimization.get("achievements_to_add", []):
                    st.markdown(f"- {a}")
            with c2:
                st.markdown("#### ATS 关键词")
                kws = optimization.get("keywords_for_ats", [])
                st.write("  ·  ".join(kws) if kws else "（无）")
                st.markdown("#### 格式建议")
                for f_ in optimization.get("formatting_suggestions", []):
                    st.markdown(f"- {f_}")
        else:
            st.info("未找到优化建议数据。")

    # --- Tab 3: 优化后简历 ---
    with tabs[2]:
        if optimized_resume:
            st.download_button(
                "⬇️ 下载优化后简历",
                optimized_resume,
                file_name="optimized_resume.md",
                mime="text/markdown",
            )
            st.markdown(optimized_resume)
        else:
            st.info("未找到优化后简历。")

    # --- Tab 4: 公司调研 ---
    with tabs[3]:
        if company:
            st.markdown("#### 近期动态")
            for x in company.get("recent_developments", []):
                st.markdown(f"- {x}")
            st.markdown("#### 文化与价值观")
            for x in company.get("culture_and_values", []):
                st.markdown(f"- {x}")
            st.markdown("#### 面试建议问题")
            for x in company.get("interview_questions", []):
                st.markdown(f"- {x}")
        else:
            st.info("未找到公司调研数据。")

    # --- Tab 5: 求职报告 ---
    with tabs[4]:
        if final_report:
            st.download_button(
                "⬇️ 下载求职报告",
                final_report,
                file_name="final_report.md",
                mime="text/markdown",
            )
            st.markdown(final_report)
        else:
            st.info("未找到求职报告。")
