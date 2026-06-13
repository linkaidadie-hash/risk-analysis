"""
风控分析 CLI 脚本
用法: python scripts/analyze.py <文件路径> [--json]
"""
import json
import sys
from pathlib import Path

# 标准包导入：加入项目根目录到 sys.path
_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

import pandas as pd
from risk_analysis.core.data_adapter import DataAdapter
from risk_analysis.core.risk_engine import RiskEngine


def analyze_file(filepath: str, source_type: str = None):
    """分析流水文件并返回风控结果"""
    path = Path(filepath)
    if not path.exists():
        return {"error": f"文件不存在: {filepath}"}

    filename = path.name
    is_wechat = "微信" in filename

    try:
        if filepath.endswith(".xlsx") or filepath.endswith(".xls"):
            if is_wechat:
                df_raw = pd.read_excel(filepath, header=16)
            else:
                df_raw = pd.read_excel(filepath)
        else:
            if is_wechat:
                df_raw = pd.read_csv(filepath, encoding="gbk", skiprows=16)
            else:
                try:
                    df_raw = pd.read_csv(filepath, encoding="gbk")
                except Exception:
                    df_raw = pd.read_csv(filepath, encoding="utf-8")
    except Exception as e:
        return {"error": f"读取文件失败: {str(e)}"}

    if df_raw is None or len(df_raw) == 0:
        return {"error": "文件为空"}

    adapter = DataAdapter()
    df = adapter.standardize(df_raw)

    if len(df) == 0:
        return {"error": "未识别到有效数据"}

    income_df = df[df["direction"] == "收入"]
    expense_df = df[df["direction"] == "支出"]
    income_sum = income_df["amount"].sum()
    expense_sum = expense_df["amount"].sum()

    engine = RiskEngine()
    behavior = engine.analyze_cash_flow_behavior(df)

    risk_score = engine.calculate_risk_score(0, behavior["behavior_risk_score"])

    if risk_score >= 0.5:
        risk_level = "⚠️ 高风险"
    elif risk_score >= 0.3:
        risk_level = "⚡ 中风险"
    else:
        risk_level = "✅ 低风险"

    days = max((df["date"].max() - df["date"].min()).days, 1)

    result = {
        "summary": {
            "source_type": adapter.source_type,
            "total_income_count": len(income_df),
            "total_income_amount": f"¥{income_sum:,.2f}",
            "total_expense_count": len(expense_df),
            "total_expense_amount": f"¥{expense_sum:,.2f}",
            "net_cashflow": f"¥{behavior['net_cashflow']:,.2f}",
            "days": days,
        },
        "cash_flow_behavior": {
            "avg_retention_hours": f"{behavior['avg_retention_hours']:.0f}小时",
            "retention_status": behavior["retention_status"],
            "turnover_rate": f"{behavior['turnover_rate']:.2f}",
            "turnover_status": behavior["turnover_status"],
            "stability_status": behavior["stability_status"],
            "pressure_status": behavior["pressure_status"],
        },
        "top_income": [],
        "top_expense": [],
        "risk_assessment": {
            "risk_score": f"{risk_score:.2f}/1.00",
            "risk_level": risk_level,
            "note": "注意：本结果仅在贷款占比=0的样本下成立，请结合银行流水核实确认",
        },
    }

    for idx, row in income_df.nlargest(10, "amount")[["date", "amount", "counterparty", "description"]].copy().iterrows():
        result["top_income"].append({
            "date": row["date"].strftime("%Y-%m-%d") if hasattr(row["date"], "strftime") else "未知",
            "amount": f"¥{row['amount']:,.2f}",
            "counterparty": str(row["counterparty"])[:30],
            "description": str(row["description"])[:50] if pd.notna(row["description"]) else "",
        })

    for idx, row in expense_df.nlargest(10, "amount")[["date", "amount", "counterparty", "description"]].copy().iterrows():
        result["top_expense"].append({
            "date": row["date"].strftime("%Y-%m-%d") if hasattr(row["date"], "strftime") else "未知",
            "amount": f"¥{row['amount']:,.2f}",
            "counterparty": str(row["counterparty"])[:30],
            "description": str(row["description"])[:50] if pd.notna(row["description"]) else "",
        })

    return result


def format_text(result):
    """格式化为友好的文本"""
    if "error" in result:
        return f"❌ 错误: {result['error']}"

    lines = []
    lines.append("=" * 50)
    lines.append("🏦 流水风控分析报告")
    lines.append("=" * 50)

    s = result["summary"]
    lines.append(f"\n📊 收支可分析来源: {s['source_type']}，共 {s['days']} 天")
    lines.append(f"   收入: {s['total_income_count']}笔, {s['total_income_amount']}")
    lines.append(f"   支出: {s['total_expense_count']}笔, {s['total_expense_amount']}")
    lines.append(f"   净现金流: {s['net_cashflow']}")

    b = result["cash_flow_behavior"]
    lines.append(f"\n💰 现金流行为分析")
    lines.append(f"   资金留存: {b['avg_retention_hours']} ({b['retention_status']})")
    lines.append(f"   资金周转: {b['turnover_rate']} ({b['turnover_status']})")
    lines.append(f"   经营稳定度: {b['stability_status']}")
    lines.append(f"   资金压力: {b['pressure_status']}")

    lines.append(f"\n💸 收入明细 TOP10:")
    for i, item in enumerate(result["top_income"][:10], 1):
        lines.append(f"   {i}. {item['date']} {item['amount']} - {item['counterparty']}")
        if item["description"]:
            lines.append(f"      备注: {item['description']}")

    lines.append(f"\n💸 支出明细 TOP10:")
    for i, item in enumerate(result["top_expense"][:10], 1):
        lines.append(f"   {i}. {item['date']} {item['amount']} - {item['counterparty']}")
        if item["description"]:
            lines.append(f"      备注: {item['description']}")

    r = result["risk_assessment"]
    lines.append(f"\n📋 风险评估")
    lines.append(f"   综合风险分值: {r['risk_score']}")
    lines.append(f"   风险等级: {r['risk_level']}")
    lines.append(f"   备注: {r['note']}")

    lines.append("\n" + "=" * 50)
    lines.append("⚠️  提示: 请核实流水数据（确认收入/支出）以确保分析结果准确")
    lines.append("=" * 50)

    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python scripts/analyze.py <文件路径> [--json]")
        sys.exit(1)

    filepath = sys.argv[1]
    result = analyze_file(filepath)

    if "--json" in sys.argv:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_text(result))