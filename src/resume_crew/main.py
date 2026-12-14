#!/usr/bin/env python
import sys
import warnings

from resume_crew.crew import ResumeCrew

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

def run():
    """
    Run the resume optimization crew.
    """
    # 候选人简历（示例占位，请替换为你的真实简历）
    resume_text = """姓名：你的名字
学校/专业：你的学校与专业
技能：Python / C++ / PyTorch ...
项目/实习经历：..."""

    # 目标岗位描述（综合 2025 年大厂真实 AI 实习 JD 整理）
    job_description = """【岗位名称】大模型算法实习生（NLP方向）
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
6. 有 RAG、微调、Agent 相关项目经验者优先；有论文或竞赛经历者加分。"""

    inputs = {
        'company_name': '百度昆仑芯',
        'job_title': '大模型算法实习生（NLP方向）',
        'resume': resume_text,
        'job_description': job_description,
    }
    ResumeCrew().crew().kickoff(inputs=inputs)

if __name__ == "__main__":
    run()
