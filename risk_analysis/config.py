import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = os.path.join(BASE_DIR, "models/default_model.pkl")
REPORT_DIR = BASE_DIR / "reports"
DATA_DIR = BASE_DIR / "data"
REPORT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

FEATURE_LOOKBACK_DAYS = 180
MIN_TXNS_FOR_ANALYSIS = 5
MAX_LIMIT = 500000
MIN_LIMIT = 5000

RISK_THRESHOLDS = {
    "high": 0.5,
    "medium": 0.3,
    "low": 0.0,
}

BEHAVIOR_RETENTION_HOURS = {
    "fast": 24,
    "short": 72,
    "normal": 168,
}

BEHAVIOR_RETENTION_SCORES = {
    "fast": 0.9,
    "short": 0.6,
    "normal": 0.3,
    "good": 0.1,
}

BEHAVIOR_TURNOVER = {
    "deficit": 1.2,
    "balanced": 0.9,
}

BEHAVIOR_TURNOVER_SCORES = {
    "deficit": 0.8,
    "balanced": 0.5,
    "surplus": 0.2,
}

STABILITY_RATIO = {
    "volatile": 0.6,
    "fluctuate": 0.8,
}

STABILITY_SCORES = {
    "volatile": 0.7,
    "fluctuate": 0.5,
    "stable": 0.2,
}

PRESSURE_RATIO = 0.1

PRESSURE_SCORES = {
    "deficit": 0.9,
    "some": 0.5,
    "ok": 0.2,
}

RISK_WEIGHT = {
    "retention": 0.3,
    "turnover": 0.3,
    "stability": 0.2,
    "pressure": 0.2,
}

LOAN_RATIO_WEIGHT = 0.6
BEHAVIOR_WEIGHT = 0.4

RISK_COEFS = {
    "high": 0.3,
    "medium": 0.6,
    "low": 1.0,
    "very_low": 1.2,
}

LIMIT_B_DAYS = 25
LIMIT_B_FACTOR = 0.65

INTEREST_RATES = {
    "high": 0.24,
    "medium": 0.18,
    "low": 0.12,
    "very_low": 0.08,
}

LOAN_CONFIG = {
    "large_loan_min": 10000,
    "small_accumulated_min": 30000,
    "inflow_outflow_ratio_range": [0.65, 1.35],
    "min_inflow_count": 1,
    "max_loan_days": 180,
    "min_loan_days": 30,
}

CASHING_CONFIG = {
    "min_txns": 2,
    "integer_ratio_threshold": 0.6,
    "common_amounts": [3000, 5000, 8000, 10000, 15000, 20000, 30000, 50000],
    "suspicious_keywords": [
        "支出", "花呗", "信息", "退款", "退款",
        "pos", "扫码", "花呗", "收款", "退款"
    ],
}

ABNORMAL_FLOW_CONFIG = {
    "min_frequency": 5,
    "time_window_days": 30,
    "match_ratio_threshold": 0.7,
    "normal_keywords": ["工资", "转账", "还款", "家用", "流水", "备用"],
}

CREDIT_ADVICE = {
    "high": {
        "advice": "❌ 拒绝授信申请",
        "reason": "违约风险较高",
        "action": "建议补充经营流水证明",
    },
    "medium": {
        "advice": "⚠️ 审慎授信",
        "reason": "存在一定风险",
        "action": "建议降低50%额度并增加担保",
    },
    "low": {
        "advice": "✅ 正常授信",
        "reason": "客户可信度高",
        "action": "可按标准流程授信",
    },
    "very_low": {
        "advice": "🌟 优质客户",
        "reason": "经营状况优秀",
        "action": "可提升授信额度",
    },
}

UI_CONFIG = {
    "page_title": "风控分析系统",
    "page_icon": "🏦",
    "layout": "wide",
    "sidebar_state": "expanded",
}

SECURITY_CONFIG = {
    "session_timeout": 3600,
    "max_upload_size": 100,
    "allowed_extensions": [".xlsx", ".csv"],
}