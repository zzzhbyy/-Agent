"""
GAIA - 全球资产配置智能研报 Agent - Streamlit Web UI
"""
import os
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import streamlit as st
import pandas as pd
from orchestrator import Orchestrator, PipelineResult, StepProgress
from config import RISK_PROFILES, ASSET_CLASSES

st.set_page_config(page_title="GAIA - 全球资产配置智能研报", page_icon="🌍", layout="wide", initial_sidebar_state="expanded")

st.markdown("""<style>
.main-header{font-size:2rem;font-weight:700;color:#1a3a5c;margin-bottom:0}
.sub-header{color:#666;font-size:0.9rem;margin-bottom:1.5rem}
.metric-card{background:#f0f4f8;border-radius:8px;padding:16px;text-align:center}
.metric-card .value{font-size:1.5rem;font-weight:700;color:#1a3a5c}
.metric-card .label{font-size:0.8rem;color:#666}
.error-issue{background:#fce4e4;border-left:4px solid #e74c3c;padding:4px 8px;margin:2px 0}
.warning-issue{background:#fef9e7;border-left:4px solid #f39c12;padding:4px 8px;margin:2px 0}
.info-issue{background:#eaf2f8;border-left:4px solid #3498db;padding:4px 8px;margin:2px 0}
</style>""", unsafe_allow_html=True)

if "result" not in st.session_state: st.session_state.result = None
if "steps" not in st.session_state: st.session_state.steps = {}
if "running" not in st.session_state: st.session_state.running = False

with st.sidebar:
    st.markdown("### ⚙️ 配置")
    api_key = st.text_input("Anthropic API Key", type="password", value=os.environ.get("ANTHROPIC_API_KEY", ""), placeholder="sk-ant-... (可选)")
    use_live = st.checkbox("使用实时市场数据", value=False)
    st.markdown("---")
    st.markdown("### 📊 风险等级说明")
    with st.expander("点击展开"):
        for level, profile in RISK_PROFILES.items():
            st.markdown(f"**{level} - {profile['name']}** | 回撤≤{profile['max_drawdown']:.0%} | 目标{profile['target_return']:.0%}")

st.markdown('<p class="main-header">🌍 GAIA - 全球资产配置智能研报 Agent</p>', unsafe_allow_html=True)
st.markdown(f'<p class="sub-header">输入一句话，自动生成专业研报（PDF + Excel + PPT）｜ {datetime.now().strftime("%Y-%m-%d")}</p>', unsafe_allow_html=True)

ec = st.columns(4)
examples = ["R3平衡型｜5月全球配置｜重点港股黄金", "R2稳健型｜月度报告｜美债黄金", "R4成长型｜季度报告｜美股数字货币", "R5进取型｜周度复盘｜全部资产"]
selected = None
for i, col in enumerate(ec):
    if col.button(examples[i], key=f"ex_{i}", use_container_width=True): selected = examples[i]

user_input = st.text_area("💬 请输入您的需求", value=selected if selected else "", placeholder="例如：帮我做一份2026年5月全球资产配置月报，客户风险偏好R3，重点看港股和黄金", height=80)

col1, col2, col3 = st.columns([2, 1, 2])
with col2:
    run_button = st.button("🚀 生成研报", type="primary", use_container_width=True, disabled=st.session_state.running)

if st.session_state.running:
    pc = st.container()
    with pc:
        st.markdown("### ⏳ 执行进度")
        sn = {"intent": "意图解析", "data": "数据采集", "analysis": "分析引擎", "compliance": "合规审查", "docs": "文档生成"}
        for sk, sn_val in sn.items():
            sd = st.session_state.steps.get(sk, {})
            s = sd.get("status", "pending"); m = sd.get("message", "")
            if s == "done": st.markdown(f"✅ **{sn_val}** —— {m}")
            elif s == "running": st.markdown(f"⏳ **{sn_val}** —— {m}")
            elif s == "error": st.markdown(f"❌ **{sn_val}** —— {m}")
            else: st.markdown(f"⬜ **{sn_val}** —— 等待中")

if st.session_state.result and st.session_state.result.success:
    result = st.session_state.result; intent = result.intent; analysis = result.analysis_result; compliance = result.compliance_report; docs = result.docs
    st.markdown("---")
    st.markdown(f"## ✅ 研报生成完成")
    st.markdown(f"**风险等级**: {intent.risk_level}（{analysis.risk_name}）｜**周期**: {intent.period}｜**总耗时**: {result.total_time:.1f}秒")
    st.markdown("### 📥 下载报告")
    dlc = st.columns(3)
    with dlc[0]:
        if docs.pdf_path and os.path.exists(docs.pdf_path):
            with open(docs.pdf_path, "rb") as f: st.download_button("📄 下载研报 PDF", f, file_name=os.path.basename(docs.pdf_path), mime="application/pdf", use_container_width=True)
        elif docs.pdf_path and docs.pdf_path.endswith(".html"):
            with open(docs.pdf_path, "rb") as f: st.download_button("📄 下载研报 HTML", f, file_name=os.path.basename(docs.pdf_path), mime="text/html", use_container_width=True)
    with dlc[1]:
        if docs.xlsx_path and os.path.exists(docs.xlsx_path):
            with open(docs.xlsx_path, "rb") as f: st.download_button("📊 下载数据 Excel", f, file_name=os.path.basename(docs.xlsx_path), use_container_width=True)
    with dlc[2]:
        if docs.pptx_path and os.path.exists(docs.pptx_path):
            with open(docs.pptx_path, "rb") as f: st.download_button("📽️ 下载演示 PPT", f, file_name=os.path.basename(docs.pptx_path), use_container_width=True)

    st.markdown("---")
    tabs = st.tabs(["📈 市场概况", "🎯 配置方案", "📊 组合指标", "🔍 深度分析", "🛡️ 合规审查", "💡 调仓建议"])
    with tabs[0]:
        st.markdown(f"<div style='background:#f0f4f8;padding:16px;border-radius:8px'>{analysis.market_summary}</div>", unsafe_allow_html=True)
        if result.market_snapshot and result.market_snapshot.assets:
            ad = [{"代码": sym, "名称": data.name, "价格": f"{data.price:.2f}", "近1月": f"{data.change_1m:+.2%}", "近3月": f"{data.change_3m:+.2%}", "波动率": f"{data.volatility:.1%}", "PE": f"{data.pe:.1f}" if data.pe else "N/A", "地区": data.region} for sym, data in result.market_snapshot.assets.items()]
            st.dataframe(pd.DataFrame(ad), use_container_width=True, hide_index=True)
    with tabs[1]:
        ad2 = [{"资产": item.asset, "建议权重": f"{item.weight:.1%}", "基准权重": f"{item.benchmark_weight:.1%}", "调整": f"{item.adjustment:+.1%}", "理由": item.reason} for item in analysis.allocations]
        st.dataframe(pd.DataFrame(ad2), use_container_width=True, hide_index=True)
        cd = pd.DataFrame({"资产": [a.asset for a in analysis.allocations], "权重": [a.weight for a in analysis.allocations]}).set_index("资产")
        st.bar_chart(cd, use_container_width=True)
    with tabs[2]:
        mc = st.columns(min(6, len(analysis.portfolio_metrics)))
        for i, (k, v) in enumerate(analysis.portfolio_metrics.items()):
            with mc[i % len(mc)]:
                st.metric(k, f"{v:.2%}" if isinstance(v, float) else v)
    with tabs[3]:
        st.markdown(f"<div style='background:#f0f4f8;padding:20px;border-radius:8px;white-space:pre-wrap'>{analysis.analysis_narrative}</div>", unsafe_allow_html=True)
        if analysis.assessments:
            st.markdown("#### 各类资产评估")
            ad3 = [{"资产": asset, "趋势": a.get("trend",""), "估值": a.get("valuation",""), "风险": a.get("risk_level",""), "建议": a.get("recommendation",""), "分析": a.get("narrative","")} for asset, a in analysis.assessments.items()]
            st.dataframe(pd.DataFrame(ad3), use_container_width=True, hide_index=True)
    with tabs[4]:
        sc = "#27ae60" if compliance.overall_pass else "#e74c3c"
        st.markdown(f"<h3 style='color:{sc}'>{'✅ 全部通过' if compliance.overall_pass else '❌ 存在未通过项'}（错误 {compliance.errors}, 警告 {compliance.warnings}, 提示 {compliance.infos}）</h3>", unsafe_allow_html=True)
        for issue in compliance.issues:
            css = "error-issue" if issue.level == "error" and not issue.passed else ("warning-issue" if issue.level == "warning" and not issue.passed else "info-issue")
            si = "✅" if issue.passed else "❌"
            st.markdown(f"<div class='{css}'><strong>{si} [{issue.rule_id}] {issue.level.upper()} - {issue.category}</strong><br>{issue.message}</div>", unsafe_allow_html=True)
        with st.expander("📋 免责声明"): st.markdown(compliance.disclaimer)
    with tabs[5]:
        for i, s in enumerate(analysis.rebalance_suggestions, 1): st.markdown(f"**{i}.** {s}")

def on_progress(sp: StepProgress):
    st.session_state.steps[sp.step] = {"status": sp.status, "message": sp.message, "duration": sp.duration}

def execute(ui, ak, ul):
    st.session_state.running = True; st.session_state.steps = {}; st.session_state.result = None
    try:
        orch = Orchestrator(use_live_data=ul, api_key=ak)
        r = orch.run(ui, progress_callback=on_progress)
        st.session_state.result = r
    except Exception as e:
        st.session_state.result = PipelineResult(success=False, error=str(e))
    finally:
        st.session_state.running = False

if run_button and user_input.strip():
    execute(user_input.strip(), api_key, use_live)
elif run_button:
    st.warning("请输入您的研究需求")
