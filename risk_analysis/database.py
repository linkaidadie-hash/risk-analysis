"""
数据库访问对象层 (DAO) - 统一管理所有数据库操作
"""
import logging
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)


class DatabaseError(Exception):
    """数据库操作异常"""
    pass


class Database:
    """数据库访问对象"""

    def __init__(self, db_path: str):
        """
        初始化数据库连接。
        
        Args:
            db_path: 数据库文件路径
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @contextmanager
    def get_connection(self):
        """
        获取数据库连接上下文管理器。
        
        Yields:
            sqlite3.Connection
        """
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"数据库事务失败: {e}")
            raise DatabaseError(f"数据库操作失败: {e}") from e
        finally:
            conn.close()

    def _init_db(self) -> None:
        """初始化数据库表和索引。"""
        with self.get_connection() as conn:
            c = conn.cursor()
            
            # 用户表
            c.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    token TEXT,
                    created_at TEXT NOT NULL,
                    last_login_at TEXT
                )
            """)
            
            # 报告表
            c.execute("""
                CREATE TABLE IF NOT EXISTS reports (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    original_filename TEXT NOT NULL,
                    stored_filename TEXT NOT NULL,
                    status TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            """)
            
            # 创建索引
            c.execute("CREATE INDEX IF NOT EXISTS idx_reports_user_id ON reports(user_id)")
            c.execute("CREATE INDEX IF NOT EXISTS idx_reports_created_at ON reports(created_at)")
            c.execute("CREATE INDEX IF NOT EXISTS idx_users_token ON users(token)")

    def create_user(self, username: str, password_hash: str, token: str) -> int:
        """
        创建新用户。
        
        Args:
            username: 用户名
            password_hash: 密码哈希值
            token: 认证令牌
        
        Returns:
            新用户的ID
        
        Raises:
            DatabaseError: 用户名已存在或数据库错误
        """
        try:
            with self.get_connection() as conn:
                c = conn.cursor()
                now = datetime.utcnow().isoformat()
                c.execute(
                    "INSERT INTO users(username, password_hash, token, created_at, last_login_at) "
                    "VALUES(?, ?, ?, ?, ?)",
                    (username, password_hash, token, now, now)
                )
                return c.lastrowid
        except sqlite3.IntegrityError:
            raise DatabaseError(f"用户名已存在: {username}")
        except sqlite3.Error as e:
            raise DatabaseError(f"创建用户失败: {e}") from e

    def get_user_by_username(self, username: str) -> Optional[dict]:
        """
        根据用户名获取用户。
        
        Args:
            username: 用户名
        
        Returns:
            用户信息字典或None
        """
        try:
            with self.get_connection() as conn:
                c = conn.cursor()
                row = c.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            logger.error(f"查询用户失败: {e}")
            return None

    def get_user_by_token(self, token: str) -> Optional[dict]:
        """
        根据令牌获取用户。
        
        Args:
            token: 认证令牌
        
        Returns:
            用户信息字典或None
        """
        try:
            with self.get_connection() as conn:
                c = conn.cursor()
                row = c.execute("SELECT * FROM users WHERE token = ?", (token,)).fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            logger.error(f"查询用户失败: {e}")
            return None

    def update_user_token(self, user_id: int, token: str) -> None:
        """
        更新用户令牌和最后登录时间。
        
        Args:
            user_id: 用户ID
            token: 新令牌
        """
        try:
            with self.get_connection() as conn:
                c = conn.cursor()
                now = datetime.utcnow().isoformat()
                c.execute(
                    "UPDATE users SET token = ?, last_login_at = ? WHERE id = ?",
                    (token, now, user_id)
                )
        except sqlite3.Error as e:
            raise DatabaseError(f"更新用户令牌失败: {e}") from e

    def create_report(self, report_id: str, user_id: int, original_filename: str,
                     stored_filename: str, status: str, result_json: str) -> None:
        """
        创建新报告。
        
        Args:
            report_id: 报告ID
            user_id: 用户ID
            original_filename: 原始文件名
            stored_filename: 存储文件名
            status: 状态（ok/error）
            result_json: 结果JSON字符串
        """
        try:
            with self.get_connection() as conn:
                c = conn.cursor()
                now = datetime.utcnow().isoformat()
                c.execute(
                    "INSERT INTO reports(id, user_id, original_filename, stored_filename, "
                    "status, result_json, created_at) VALUES(?, ?, ?, ?, ?, ?, ?)",
                    (report_id, user_id, original_filename, stored_filename, status, result_json, now)
                )
        except sqlite3.Error as e:
            raise DatabaseError(f"创建报告失败: {e}") from e

    def get_report(self, report_id: str, user_id: int) -> Optional[dict]:
        """
        获取单个报告。
        
        Args:
            report_id: 报告ID
            user_id: 用户ID（验证所有权）
        
        Returns:
            报告字典或None
        """
        try:
            with self.get_connection() as conn:
                c = conn.cursor()
                row = c.execute(
                    "SELECT * FROM reports WHERE id = ? AND user_id = ?",
                    (report_id, user_id)
                ).fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            logger.error(f"查询报告失败: {e}")
            return None

    def list_reports(self, user_id: int, page: int = 1, page_size: int = 10) -> tuple[list[dict], int]:
        """
        分页获取用户报告列表。
        
        Args:
            user_id: 用户ID
            page: 页码（从1开始）
            page_size: 每页数量
        
        Returns:
            (报告列表, 总数)
        """
        try:
            with self.get_connection() as conn:
                c = conn.cursor()
                
                # 获取总数
                total = c.execute(
                    "SELECT COUNT(*) FROM reports WHERE user_id = ?",
                    (user_id,)
                ).fetchone()[0]
                
                # 获取分页数据
                offset = (page - 1) * page_size
                rows = c.execute(
                    "SELECT id, original_filename, status, created_at FROM reports "
                    "WHERE user_id = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
                    (user_id, page_size, offset)
                ).fetchall()
                
                return [dict(r) for r in rows], total
        except sqlite3.Error as e:
            logger.error(f"查询报告列表失败: {e}")
            return [], 0

    def delete_report(self, report_id: str, user_id: int) -> bool:
        """
        删除报告。
        
        Args:
            report_id: 报告ID
            user_id: 用户ID（验证所有权）
        
        Returns:
            是否删除成功
        """
        try:
            with self.get_connection() as conn:
                c = conn.cursor()
                c.execute(
                    "DELETE FROM reports WHERE id = ? AND user_id = ?",
                    (report_id, user_id)
                )
                return c.rowcount > 0
        except sqlite3.Error as e:
            logger.error(f"删除报告失败: {e}")
            return False

    def get_user_report_count(self, user_id: int) -> int:
        """
        获取用户的报告总数。
        
        Args:
            user_id: 用户ID
        
        Returns:
            报告总数
        """
        try:
            with self.get_connection() as conn:
                c = conn.cursor()
                return c.execute(
                    "SELECT COUNT(*) FROM reports WHERE user_id = ?",
                    (user_id,)
                ).fetchone()[0]
        except sqlite3.Error as e:
            logger.error(f"查询报告计数失败: {e}")
            return 0

    def get_user_stats(self, user_id: int) -> dict[str, Any]:
        """
        获取用户统计信息。
        
        Args:
            user_id: 用户ID
        
        Returns:
            统计信息字典
        """
        try:
            with self.get_connection() as conn:
                c = conn.cursor()
                
                total = c.execute(
                    "SELECT COUNT(*) FROM reports WHERE user_id = ?",
                    (user_id,)
                ).fetchone()[0]
                
                success = c.execute(
                    "SELECT COUNT(*) FROM reports WHERE user_id = ? AND status = 'ok'",
                    (user_id,)
                ).fetchone()[0]
                
                latest = c.execute(
                    "SELECT created_at FROM reports WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
                    (user_id,)
                ).fetchone()
                
                return {
                    "total_reports": total,
                    "success_reports": success,
                    "last_activity": latest[0] if latest else None
                }
        except sqlite3.Error as e:
            logger.error(f"查询用户统计失败: {e}")
            return {"total_reports": 0, "success_reports": 0, "last_activity": None}
