"""
调度层 - 串联意图解析、数据采集、分析引擎、合规审查、文档生成五大模块
"""
import os
import time
import traceback
from dataclasses import dataclass, field
from typing import Optional, Callable


@dataclass
class PipelineResult:
    success: bool
    intent: Optional[object] = None
    market_snapshot: Optional[object] = None
    analysis_result: Optional[object] = None
    compliance_report: Optional[object] = None
    docs: Optional[object] = None
    error: str = ""
    step_times: dict = field(default_factory=dict)
    total_time: float = 0.0


@dataclass
class StepProgress:
    step: str
    status: str
    message: str = ""
    duration: float = 0.0


class Orchestrator:

    def __init__(self, use_live_data: bool = False, api_key: Optional[str] = None):
        self.use_live_data = use_live_data
        self.api_key = api_key
        self._init_modules()

    def _init_modules(self):
        from modules.intent_parser import IntentParser
        from modules.data_collector import DataCollector
        from modules.analysis_engine import AnalysisEngine
        from modules.compliance_checker import ComplianceChecker
        from modules.doc_generator import DocGenerator
        from config import RISK_PROFILES
        self.intent_parser = IntentParser(api_key=self.api_key)
        self.data_collector = DataCollector(use_live=self.use_live_data)
        self.analysis_engine = AnalysisEngine(api_key=self.api_key)
        self.compliance_checker = ComplianceChecker()
        self.doc_generator = DocGenerator()
        self.RISK_PROFILES = RISK_PROFILES

    def run(self, user_input: str, progress_callback: Optional[Callable[[StepProgress], None]] = None) -> PipelineResult:
        result = PipelineResult(success=False)
        start_time = time.time()
        try:
            self._notify(progress_callback, "intent", "running", "正在解析用户意图...")
            t0 = time.time()
            result.intent = self.intent_parser.parse(user_input)
            result.step_times["intent"] = time.time() - t0
            self._notify(progress_callback, "intent", "done", f"解析完成：风险等级 {result.intent.risk_level}，关注 {', '.join(result.intent.focus_assets) if result.intent.focus_assets else '全球'}", result.step_times["intent"])

            self._notify(progress_callback, "data", "running", "正在采集市场数据...")
            t0 = time.time()
            result.market_snapshot = self.data_collector.collect()
            result.step_times["data"] = time.time() - t0
            asset_count = len(result.market_snapshot.assets) if result.market_snapshot else 0
            self._notify(progress_callback, "data", "done", f"数据采集完成：{asset_count} 项资产，来源 {result.market_snapshot.data_source}", result.step_times["data"])

            self._notify(progress_callback, "analysis", "running", "正在生成配置方案与分析报告...")
            t0 = time.time()
            result.analysis_result = self.analysis_engine.analyze(result.intent, result.market_snapshot)
            result.step_times["analysis"] = time.time() - t0
            self._notify(progress_callback, "analysis", "done", f"分析完成：{len(result.analysis_result.allocations)} 类资产配置", result.step_times["analysis"])

            self._notify(progress_callback, "compliance", "running", "正在执行合规审查（12项检查）...")
            t0 = time.time()
            risk_profile = self.RISK_PROFILES.get(result.intent.risk_level, self.RISK_PROFILES["R3"])
            result.compliance_report = self.compliance_checker.check(result.analysis_result, risk_profile, result.intent)
            result.step_times["compliance"] = time.time() - t0
            self._notify(progress_callback, "compliance", "done", f"合规审查完成：{'✅ 全部通过' if result.compliance_report.overall_pass else '❌ 存在未通过项'}", result.step_times["compliance"])

            self._notify(progress_callback, "docs", "running", "正在生成报告文档（PDF + Excel + PPT）...")
            t0 = time.time()
            result.docs = self.doc_generator.generate_all(result.analysis_result, result.compliance_report, result.intent, result.market_snapshot)
            result.step_times["docs"] = time.time() - t0
            files_generated = sum(1 for p in [result.docs.pdf_path, result.docs.xlsx_path, result.docs.pptx_path] if p)
            self._notify(progress_callback, "docs", "done", f"文档生成完成：{files_generated} 份文档已就绪", result.step_times["docs"])
            result.success = True
            result.total_time = time.time() - start_time
        except Exception as e:
            result.error = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
            self._notify(progress_callback, "error", "error", f"执行失败：{str(e)}")
            result.total_time = time.time() - start_time
        return result

    def _notify(self, callback, step, status, message, duration=0.0):
        if callback:
            callback(StepProgress(step=step, status=status, message=message, duration=duration))

    def run_with_stream(self, user_input: str) -> PipelineResult:
        def print_progress(sp: StepProgress):
            icons = {"running": "⏳", "done": "✅", "error": "❌"}
            icon = icons.get(sp.status, "  ")
            if sp.status == "running": print(f"  {icon} {sp.message}")
            else: print(f"  {icon} {sp.message} ({sp.duration:.1f}s)")
        print(f"\n🚀 GAIA Agent 启动...")
        print(f"📝 用户输入: {user_input}\n")
        result = self.run(user_input, progress_callback=print_progress)
        if result.success:
            print(f"\n{'='*60}\n✅ 任务完成！总耗时 {result.total_time:.1f}s\n{'='*60}")
            if result.docs:
                print(f"\n📄 生成文件：")
                if result.docs.pdf_path: print(f"  研报 PDF: {result.docs.pdf_path}")
                if result.docs.xlsx_path: print(f"  数据 Excel: {result.docs.xlsx_path}")
                if result.docs.pptx_path: print(f"  演示 PPT: {result.docs.pptx_path}")
        else:
            print(f"\n❌ 执行失败: {result.error}")
        return result


def main():
    import argparse
    parser = argparse.ArgumentParser(description="GAIA - 全球资产配置智能研报 Agent")
    parser.add_argument("input", nargs="?", default="", help="用户输入")
    parser.add_argument("--live", action="store_true", help="使用实时市场数据")
    parser.add_argument("--api-key", type=str, default="", help="Anthropic API Key")
    args = parser.parse_args()
    if not args.input:
        print("=" * 60)
        print("  GAIA - 全球资产配置智能研报 Agent")
        print("=" * 60)
        print('\n用法示例：python -m orchestrator "帮我做一份R3平衡型的5月全球配置报告，重点关注港股和黄金"')
        print('         python -m orchestrator --live "R2稳健型月度报告"')
        return
    api_key = args.api_key or os.environ.get("ANTHROPIC_API_KEY", "")
    orch = Orchestrator(use_live_data=args.live, api_key=api_key)
    orch.run_with_stream(args.input)


if __name__ == "__main__":
    main()
