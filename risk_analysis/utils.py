"""
公共工具函数模块 - 集中管理所有工具函数
"""
import hashlib
import logging
import re
import secrets
from typing import Any, Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


# ============================================================================
# 金额处理函数
# ============================================================================

def convert_yuan_to_wan(value: float) -> float:
    """
    将元转换为万元，保留2位小数。
    
    Args:
        value: 金额（单位：元）
    
    Returns:
        金额（单位：万元）
    """
    return round(float(value) / 10000.0, 2)


def parse_amount(value: Any) -> float:
    """
    将任意格式的金额解析为浮点数。
    
    支持的格式：
    - 数字类型（int, float, numpy数值）
    - 字符串（包含¥、￥、逗号等符号）
    
    Args:
        value: 金额值
    
    Returns:
        解析后的金额（float）
    
    Examples:
        >>> parse_amount("¥1,234.56")
        1234.56
        >>> parse_amount(None)
        0.0
    """
    if pd.isna(value):
        return 0.0
    
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    
    text = str(value).strip()
    # 去除货币符号
    text = text.replace(",", "").replace("¥", "").replace("￥", "")
    # 保留数字和小数点
    text = re.sub(r"[^0-9.\-]", "", text)
    
    if not text or text in {"-", ".", "-."}:
        return 0.0
    
    try:
        return float(text)
    except ValueError:
        logger.warning(f"无法解析金额: {value}")
        return 0.0


# ============================================================================
# 文本处理函数
# ============================================================================

def normalize_text(value: Any) -> str:
    """
    规范化文本：处理NaN、去除首尾空格。
    
    Args:
        value: 输入值
    
    Returns:
        规范化后的文本
    """
    if pd.isna(value):
        return ""
    return str(value).strip()


def extract_keywords(text: str, keywords: list[str], case_sensitive: bool = False) -> Optional[str]:
    """
    从文本中提取匹配的关键词（返回第一个匹配项）。
    
    Args:
        text: 待搜索的文本
        keywords: 关键词列表
        case_sensitive: 是否区分大小写
    
    Returns:
        第一个匹配的关键词，或None
    """
    search_text = text if case_sensitive else text.lower()
    for kw in keywords:
        search_kw = kw if case_sensitive else kw.lower()
        if search_kw in search_text:
            return kw
    return None


def has_any_keyword(text: str, keywords: list[str]) -> bool:
    """检查文本是否包含任何关键词。"""
    text_lower = text.lower()
    return any(kw.lower() in text_lower for kw in keywords)


# ============================================================================
# 密码安全函数
# ============================================================================

def hash_password(password: str, salt: Optional[str] = None) -> str:
    """
    使用SHA256对密码进行加盐哈希。
    
    Args:
        password: 明文密码
        salt: 盐值（若为None则自动生成）
    
    Returns:
        格式为 "salt$digest" 的哈希字符串
    """
    salt = salt or secrets.token_hex(16)
    digest = hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()
    return f"{salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    """
    验证密码是否与存储的哈希匹配。
    
    Args:
        password: 待验证的明文密码
        stored_hash: 存储的哈希字符串
    
    Returns:
        验证结果
    """
    if "$" not in stored_hash:
        return False
    
    try:
        salt, _ = stored_hash.split("$", 1)
        return hash_password(password, salt) == stored_hash
    except Exception as e:
        logger.error(f"密码验证失败: {e}")
        return False


# ============================================================================
# 验证函数
# ============================================================================

def validate_username(username: str) -> tuple[bool, str]:
    """
    验证用户名格式。
    
    要求：
    - 长度 3-20 位
    - 只能包含字母、数字、下划线
    
    Returns:
        (是否有效, 错误信息)
    """
    if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", username):
        return False, "用户名需为 3-20 位字母、数字或下划线"
    return True, ""


def validate_password(password: str) -> tuple[bool, str]:
    """
    验证密码强度。
    
    要求：
    - 至少 6 位
    
    Returns:
        (是否有效, 错误信息)
    """
    if len(password) < 6:
        return False, "密码至少 6 位"
    return True, ""


def is_allowed_filename(filename: str, allowed_extensions: set[str]) -> bool:
    """
    检查文件名是否被允许。
    
    Args:
        filename: 文件名
        allowed_extensions: 允许的扩展名集合（不含点号）
    
    Returns:
        文件是否被允许
    """
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed_extensions


# ============================================================================
# 时间处理函数
# ============================================================================

def calculate_hours_between(dt1: pd.Timestamp, dt2: pd.Timestamp) -> float:
    """
    计算两个时间戳之间的小时数。
    
    Args:
        dt1: 起始时间
        dt2: 终止时间（应晚于dt1）
    
    Returns:
        小时数
    """
    if pd.isna(dt1) or pd.isna(dt2):
        return 0.0
    try:
        return (dt2 - dt1).total_seconds() / 3600
    except Exception as e:
        logger.error(f"时间计算失败: {e}")
        return 0.0


# ============================================================================
# 数据检查函数
# ============================================================================

def is_valid_dataframe(df: pd.DataFrame, required_columns: list[str]) -> tuple[bool, str]:
    """
    检查DataFrame是否有效。
    
    Args:
        df: 待检查的DataFrame
        required_columns: 必需的列名
    
    Returns:
        (是否有效, 错误信息)
    """
    if df is None or df.empty:
        return False, "数据为空"
    
    missing = set(required_columns) - set(df.columns)
    if missing:
        return False, f"缺少必需列: {missing}"
    
    return True, ""


# ============================================================================
# 日志工具
# ============================================================================

def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """
    配置日志记录器。
    
    Args:
        name: 日志记录器名称
        level: 日志级别
    
    Returns:
        配置后的日志记录器
    """
    logger_obj = logging.getLogger(name)
    logger_obj.setLevel(level)
    
    if not logger_obj.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger_obj.addHandler(handler)
    
    return logger_obj
