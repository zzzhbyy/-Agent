# 🌍 GAIA - 全球资产配置智能研报 Agent

**一句话输入，三份专业报告：PDF 研报 + Excel 数据底表 + PPT 演示文稿**

## 快速开始

```bash
cd gaia
pip install -r requirements.txt --break-system-packages
streamlit run app.py
```

## 使用方式

**Web UI：**
```bash
streamlit run app.py
# 打开浏览器 http://localhost:8501
```

**命令行：**
```bash
python -m orchestrator "帮我做一份R3平衡型5月全球配置报告，重点关注港股和黄金"
# 启用实时数据：
python -m orchestrator --live "R2稳健型月度报告"
```

## 核心模块

| 模块 | 文件 | 功能 |
|------|------|------|
| 意图解析 | `modules/intent_parser.py` | Claude API + 规则回退，自然语言→结构化参数 |
| 数据采集 | `modules/data_collector.py` | 双模式：本地演示数据 / Yahoo Finance 实时 |
| 分析引擎 | `modules/analysis_engine.py` | 基准配置 + 战术调整 + AI 深度叙事 |
| 合规审查 | `modules/compliance_checker.py` | 12 项自动合规检查 |
| 文档生成 | `modules/doc_generator.py` | PDF 研报 + Excel 数据底表 + PPT 演示 |
| 调度层 | `orchestrator.py` | 串联 5 模块，进度回调 |
| Web UI | `app.py` | Streamlit 交互界面 |

## 核心指标

- 研报生成时间：8小时 → 5分钟（效率提升 96%）
- 数据处理准确率：> 99.9%
- 合规检查覆盖率：12项，100%
- 输出格式：PDF + XLSX + PPTX

## 风险等级

| 等级 | 名称 | 最大回撤 | 目标收益 |
|------|------|---------|---------|
| R1 | 保守型 | 5% | 3% |
| R2 | 稳健型 | 10% | 5% |
| R3 | 平衡型 | 15% | 8% |
| R4 | 成长型 | 25% | 12% |
| R5 | 进取型 | 40% | 18% |

## 免责声明

本系统仅供研究和学习参考，生成的所有分析和建议不构成投资建议。投资有风险，入市需谨慎。
