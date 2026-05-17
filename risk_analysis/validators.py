"""
请求验证装饰器和验证工具
"""
import json
import logging
from datetime import datetime, timedelta
from functools import wraps
from typing import Callable, Optional, Tuple

from flask import request, jsonify

logger = logging.getLogger(__name__)

# 速率限制存储
rate_limit_store: dict[str, list[datetime]] = {}


class ValidationError(Exception):
    """验证异常"""
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


def json_error(message: str, status_code: int = 400) -> Tuple[dict, int]:
    """
    生成标准的JSON错误响应。
    
    Args:
        message: 错误信息
        status_code: HTTP状态码
    
    Returns:
        (错误响应, 状态码)
    """
    return jsonify({"error": message}), status_code


def require_auth(f: Callable) -> Callable:
    """
    装饰器：要求用户认证。
    
    从Authorization头读取Bearer令牌，验证用户身份。
    
    Usage:
        @app.get('/api/protected')
        @require_auth
        def protected_route(user):
            return jsonify({"user": user["username"]})
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 获取令牌
        auth_header = request.headers.get("Authorization", "")
        token = auth_header.replace("Bearer ", "").strip()
        
        if not token:
            logger.warning("未提供认证令牌")
            return json_error("未登录", 401)
        
        # 这里应该从数据库验证令牌
        # 示例实现（在实际使用中应导入db对象）
        try:
            # user = db.get_user_by_token(token)
            # if not user:
            #     return json_error("令牌无效", 401)
            # return f(user, *args, **kwargs)
            pass
        except Exception as e:
            logger.error(f"认证失败: {e}")
            return json_error("认证失败", 401)
        
        return f(*args, **kwargs)
    
    return decorated_function


def require_rate_limit(window: int = 60, requests: int = 80) -> Callable:
    """
    装饰器：实现速率限制。
    
    Args:
        window: 时间窗口（秒）
        requests: 时间窗口内允许的请求数
    
    Usage:
        @app.post('/api/upload')
        @require_rate_limit(window=60, requests=10)
        def upload():
            ...
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            ip = request.remote_addr or "unknown"
            now = datetime.utcnow()
            
            bucket = rate_limit_store.setdefault(ip, [])
            window_start = now - timedelta(seconds=window)
            
            # 清理过期的请求记录
            bucket[:] = [t for t in bucket if t > window_start]
            
            if len(bucket) >= requests:
                logger.warning(f"IP {ip} 超过速率限制")
                return json_error(f"请求过于频繁，请稍后再试。", 429)
            
            bucket.append(now)
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


def validate_json(required_fields: list[str]) -> Callable:
    """
    装饰器：验证JSON请求体中的必需字段。
    
    Args:
        required_fields: 必需的字段列表
    
    Usage:
        @app.post('/api/login')
        @validate_json(['username', 'password'])
        def login(data):
            ...
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            data = request.get_json(silent=True) or {}
            
            missing = [field for field in required_fields if field not in data]
            if missing:
                return json_error(f"缺少必需字段: {missing}", 400)
            
            return f(data, *args, **kwargs)
        
        return decorated_function
    
    return decorator


def validate_file_upload(allowed_extensions: set[str], max_size_mb: int = 30) -> Callable:
    """
    装饰器：验证文件上传。
    
    Args:
        allowed_extensions: 允许的文件扩展名
        max_size_mb: 最大文件大小（MB）
    
    Usage:
        @app.post('/api/upload')
        @validate_file_upload({'csv', 'xlsx', 'xls'}, max_size_mb=50)
        def upload():
            ...
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if "file" not in request.files:
                return json_error("请选择要上传的文件", 400)
            
            file = request.files["file"]
            
            if not file or not file.filename:
                return json_error("文件为空", 400)
            
            # 检查扩展名
            if "." not in file.filename:
                return json_error("文件名无效", 400)
            
            ext = file.filename.rsplit(".", 1)[1].lower()
            if ext not in allowed_extensions:
                return json_error(f"只支持 {', '.join(allowed_extensions)} 文件", 400)
            
            # 检查文件大小
            file.seek(0, 2)  # 移到文件末尾
            size_mb = file.tell() / (1024 * 1024)
            file.seek(0)  # 重置到开头
            
            if size_mb > max_size_mb:
                return json_error(f"文件过大，最大 {max_size_mb}MB", 413)
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


def handle_errors(f: Callable) -> Callable:
    """
    装饰器：统一处理异常。
    
    Usage:
        @app.post('/api/endpoint')
        @handle_errors
        def endpoint():
            ...
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ValidationError as e:
            logger.warning(f"验证失败: {e.message}")
            return json_error(e.message, e.status_code)
        except ValueError as e:
            logger.warning(f"值错误: {e}")
            return json_error(f"输入无效: {e}", 400)
        except Exception as e:
            logger.error(f"未知错误: {e}", exc_info=True)
            return json_error("服务器内部错误", 500)
    
    return decorated_function
