"""
GAIA - 全球资产配置智能研报 Agent
配置常量：资产类别、风险等级、合规规则、模型参数
"""

# ============================================================
# 资产类别定义
# ============================================================
ASSET_CLASSES = {
    "美股": {
        "symbols": {"SPY": "^GSPC", "NASDAQ": "^IXIC", "DOW": "^DJI"},
        "benchmark": "SPY",
        "currency": "USD",
        "region": "美国",
    },
    "港股": {
        "symbols": {"HSI": "^HSI", "HSCEI": "^HSCEI", "HSTECH": "^HSTECH"},
        "benchmark": "HSI",
        "currency": "HKD",
        "region": "香港",
    },
    "A股": {
        "symbols": {"SSE": "000001.SS", "SZSE": "399001.SZ", "CSI300": "000300.SS"},
        "benchmark": "CSI300",
        "currency": "CNY",
        "region": "中国内地",
    },
    "黄金": {
        "symbols": {"GOLD": "GC=F", "GOLD_ETF": "GLD"},
        "benchmark": "GOLD",
        "currency": "USD",
        "region": "全球",
    },
    "原油": {
        "symbols": {"WTI": "CL=F", "BRENT": "BZ=F"},
        "benchmark": "WTI",
        "currency": "USD",
        "region": "全球",
    },
    "美债": {
        "symbols": {"US10Y": "^TNX", "US2Y": "2YY=F", "TIPS": "TIP"},
        "benchmark": "US10Y",
        "currency": "USD",
        "region": "美国",
    },
    "数字货币": {
        "symbols": {"BTC": "BTC-USD", "ETH": "ETH-USD"},
        "benchmark": "BTC",
        "currency": "USD",
        "region": "全球",
    },
}

# ============================================================
# 风险等级定义
# ============================================================
RISK_PROFILES = {
    "R1": {
        "name": "保守型",
        "description": "本金安全优先，追求稳定收益",
        "max_drawdown": 0.05,
        "target_return": 0.03,
        "allocation": {
            "美债": 0.50,
            "黄金": 0.20,
            "货币基金": 0.30,
        },
        "forbidden": ["数字货币"],
    },
    "R2": {
        "name": "稳健型",
        "description": "控制风险前提下追求适度增值",
        "max_drawdown": 0.10,
        "target_return": 0.05,
        "allocation": {
            "美债": 0.35,
            "美股": 0.20,
            "A股": 0.15,
            "黄金": 0.20,
            "货币基金": 0.10,
        },
        "forbidden": ["数字货币", "原油"],
    },
    "R3": {
        "name": "平衡型",
        "description": "兼顾收益与风险，适合中长期配置",
        "max_drawdown": 0.15,
        "target_return": 0.08,
        "allocation": {
            "美股": 0.25,
            "港股": 0.15,
            "A股": 0.20,
            "黄金": 0.15,
            "美债": 0.15,
            "原油": 0.10,
        },
        "forbidden": ["数字货币"],
    },
    "R4": {
        "name": "成长型",
        "description": "追求较高收益，接受较大波动",
        "max_drawdown": 0.25,
        "target_return": 0.12,
        "allocation": {
            "美股": 0.30,
            "港股": 0.20,
            "A股": 0.15,
            "黄金": 0.10,
            "原油": 0.10,
            "数字货币": 0.05,
            "美债": 0.10,
        },
        "forbidden": [],
    },
    "R5": {
        "name": "进取型",
        "description": "追求长期资本增值，容忍大幅波动",
        "max_drawdown": 0.40,
        "target_return": 0.18,
        "allocation": {
            "美股": 0.30,
            "港股": 0.15,
            "A股": 0.10,
            "数字货币": 0.15,
            "原油": 0.10,
            "黄金": 0.10,
            "美债": 0.10,
        },
        "forbidden": [],
    },
}

# ============================================================
# 合规审查规则（12 项）
# ============================================================
COMPLIANCE_RULES = [
    {
        "id": "C001",
        "level": "error",
        "category": "风险匹配",
        "rule": "配置方案中禁止包含用户风险等级不允许的资产类别",
        "check": "forbidden_asset",
    },
    {
        "id": "C002",
        "level": "error",
        "category": "风险匹配",
        "rule": "方案最大回撤不得超过用户风险承受上限",
        "check": "max_drawdown",
    },
    {
        "id": "C003",
        "level": "warning",
        "category": "集中度",
        "rule": "单一资产类别配置比例不得超过 40%",
        "check": "concentration",
    },
    {
        "id": "C004",
        "level": "warning",
        "category": "集中度",
        "rule": "单一国家/地区风险敞口不得超过 60%",
        "check": "region_concentration",
    },
    {
        "id": "C005",
        "level": "info",
        "category": "流动性",
        "rule": "低流动性资产（另类投资）占比不得超过 20%",
        "check": "liquidity",
    },
    {
        "id": "C006",
        "level": "warning",
        "category": "相关性",
        "rule": "组合内资产间平均相关系数建议低于 0.7",
        "check": "correlation",
    },
    {
        "id": "C007",
        "level": "info",
        "category": "货币风险",
        "rule": "非人民币计价资产占比高时提示汇率风险",
        "check": "currency_risk",
    },
    {
        "id": "C008",
        "level": "error",
        "category": "合规声明",
        "rule": "所有建议必须附合规声明",
        "check": "disclaimer",
    },
    {
        "id": "C009",
        "level": "warning",
        "category": "调仓频率",
        "rule": "月度调仓频率建议不超过 2 次",
        "check": "rebalance_frequency",
    },
    {
        "id": "C010",
        "level": "info",
        "category": "费用",
        "rule": "组合综合费率建议控制在 1.5% 以内",
        "check": "fee_ratio",
    },
    {
        "id": "C011",
        "level": "warning",
        "category": "估值",
        "rule": "对估值处于历史高位的资产给出风险提示",
        "check": "valuation_alert",
    },
    {
        "id": "C012",
        "level": "info",
        "category": "宏观环境",
        "rule": "结合当前宏观经济环境给出定性风险提示",
        "check": "macro_environment",
    },
]

# ============================================================
# 数据源配置
# ============================================================
DATA_SOURCES = {
    "yahoo_finance": {
        "enabled": True,
        "description": "Yahoo Finance API（美股/港股/黄金/原油/美债）",
    },
    "eastmoney": {
        "enabled": True,
        "description": "东方财富（A股数据）",
    },
    "local_cache": {
        "enabled": True,
        "ttl_hours": 24,
        "description": "本地缓存，避免重复请求",
    },
}

# 演示用本地缓存数据（2026年4月实际市场数据近似值）
DEMO_MARKET_DATA = {
    "SPY": {"name": "标普500", "price": 6280, "change_1m": -0.021, "change_3m": 0.018, "volatility": 0.16, "pe": 24.5, "region": "美国"},
    "NASDAQ": {"name": "纳斯达克", "price": 21500, "change_1m": -0.028, "change_3m": 0.014, "volatility": 0.22, "pe": 38.2, "region": "美国"},
    "^HSI": {"name": "恒生指数", "price": 24100, "change_1m": 0.035, "change_3m": 0.082, "volatility": 0.20, "pe": 11.2, "region": "香港"},
    "^HSTECH": {"name": "恒生科技", "price": 5890, "change_1m": 0.052, "change_3m": 0.115, "volatility": 0.28, "pe": 22.8, "region": "香港"},
    "000300.SS": {"name": "沪深300", "price": 4520, "change_1m": 0.018, "change_3m": 0.041, "volatility": 0.18, "pe": 14.3, "region": "中国内地"},
    "000001.SS": {"name": "上证指数", "price": 3480, "change_1m": 0.012, "change_3m": 0.035, "volatility": 0.15, "pe": 13.8, "region": "中国内地"},
    "GC=F": {"name": "黄金期货", "price": 3780, "change_1m": 0.048, "change_3m": 0.125, "volatility": 0.13, "pe": None, "region": "全球"},
    "GLD": {"name": "黄金ETF", "price": 352, "change_1m": 0.047, "change_3m": 0.122, "volatility": 0.12, "pe": None, "region": "全球"},
    "CL=F": {"name": "WTI原油", "price": 72.5, "change_1m": -0.035, "change_3m": -0.018, "volatility": 0.28, "pe": None, "region": "全球"},
    "BZ=F": {"name": "布伦特原油", "price": 76.8, "change_1m": -0.032, "change_3m": -0.015, "volatility": 0.26, "pe": None, "region": "全球"},
    "^TNX": {"name": "美国10年国债收益率", "price": 4.65, "change_1m": 0.08, "change_3m": 0.15, "volatility": 0.10, "pe": None, "region": "美国"},
    "BTC-USD": {"name": "比特币", "price": 87500, "change_1m": 0.065, "change_3m": 0.22, "volatility": 0.45, "pe": None, "region": "全球"},
    "ETH-USD": {"name": "以太坊", "price": 4200, "change_1m": 0.042, "change_3m": 0.18, "volatility": 0.52, "pe": None, "region": "全球"},
}

# 资产相关性矩阵（基于近3年历史数据近似值）
DEMO_CORRELATION_MATRIX = {
    ("美股", "美股"): 1.00, ("美股", "港股"): 0.65, ("美股", "A股"): 0.42,
    ("美股", "黄金"): -0.15, ("美股", "原油"): 0.45, ("美股", "美债"): -0.35, ("美股", "数字货币"): 0.40,
    ("港股", "港股"): 1.00, ("港股", "A股"): 0.72, ("港股", "黄金"): -0.08,
    ("港股", "原油"): 0.38, ("港股", "美债"): -0.28, ("港股", "数字货币"): 0.35,
    ("A股", "A股"): 1.00, ("A股", "黄金"): -0.05, ("A股", "原油"): 0.30,
    ("A股", "美债"): -0.22, ("A股", "数字货币"): 0.25,
    ("黄金", "黄金"): 1.00, ("黄金", "原油"): 0.32, ("黄金", "美债"): 0.45, ("黄金", "数字货币"): -0.10,
    ("原油", "原油"): 1.00, ("原油", "美债"): -0.20, ("原油", "数字货币"): 0.15,
    ("美债", "美债"): 1.00, ("美债", "数字货币"): -0.18,
    ("数字货币", "数字货币"): 1.00,
}

# ============================================================
# Claude API 配置
# ============================================================
CLAUDE_CONFIG = {
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 4096,
    "temperature": 0.3,
}

# ============================================================
# 输出配置
# ============================================================
OUTPUT_CONFIG = {
    "pdf": {
        "page_size": "A4",
        "font_family": "SimSun",
        "title_font_size": 22,
        "body_font_size": 11,
    },
    "excel": {
        "sheet_names": ["数据底表", "配置方案", "风险指标", "合规审查"],
    },
    "ppt": {
        "slide_width": 13.333,
        "slide_height": 7.5,
    },
}
