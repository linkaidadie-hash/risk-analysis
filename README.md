# 银行流水风控分析系统

银行流水风控分析 Demo，支持流水解析、风险评估、授信建议。

## 环境准备

```bash
# 创建虚拟环境（推荐 Python 3.10+）
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate       # Windows

# 安装依赖
pip install -r requirements.txt
```

## 启动 API

```bash
python -m risk_analysis.http_api
```

服务启动后访问：
- 登录页：http://localhost:5000/
- 控制台：http://localhost:5000/dashboard.html
- 报告列表：http://localhost:5000/report.html

## 使用 CLI

```bash
python scripts/analyze.py examples/sample.csv
python scripts/analyze.py examples/sample.csv --json
```

## 上传样例文件测试

1. 注册账号并登录
2. 在控制台上传 CSV 或 Excel 流水文件
3. 系统自动分析并显示风控报告

## 项目结构

```
risk_analysis/
  templates/          # HTML 模板
    login.html        # 登录页
    dashboard.html    # 控制台
    report.html      # 报告列表
  static/
    app.css          # 样式
    app.js           # 前端逻辑
  core/
    risk_engine.py   # 风控引擎
    data_adapter.py  # 数据适配器
    new_engine.py    # 新版分析引擎
  http_api.py        # Flask HTTP API
  config.py         # 配置
  credit_limit.py    # 授信额度计算
scripts/
  analyze.py         # CLI 分析脚本
examples/
  sample.csv         # 脱敏样例数据
pyproject.toml       # 项目配置
requirements.txt    # Python 依赖
```

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/register` | POST | 注册账号 |
| `/api/login` | POST | 登录 |
| `/api/logout` | POST | 退出 |
| `/api/upload` | POST | 上传流水文件分析 |
| `/api/reports` | GET | 获取报告列表 |
| `/api/report/<id>` | GET | 获取单条报告详情 |
| `/api/stats` | GET | 获取统计数据 |
| `/health` | GET | 健康检查 |