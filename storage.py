# -*- coding: utf-8 -*-
"""SQLite 数据层：账单记录的增删改查与月度统计。"""
import sqlite3
import os
from datetime import datetime
from typing import List, Tuple, Optional

DB_NAME = "account_book.db"

# 分类常量
EXPENSE_CATEGORIES = [
    "餐饮", "交通", "购物", "居住", "娱乐", "医疗", "教育", "其他支出"
]
INCOME_CATEGORIES = [
    "工资", "奖金", "投资", "兼职", "红包", "其他收入"
]


def _db_path() -> str:
    """在安卓上把数据库放到应用私有目录，桌面端放到脚本目录。"""
    base = os.environ.get("ANDROID_PRIVATE") or os.path.dirname(
        os.path.abspath(__file__))
    return os.path.join(base, DB_NAME)


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL CHECK(kind IN ('expense','income')),
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                note TEXT DEFAULT '',
                date TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_date ON records(date)")


def add_record(kind: str, category: str, amount: float,
               note: str, date: str) -> int:
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO records(kind,category,amount,note,date,created_at)"
            " VALUES(?,?,?,?,?,?)",
            (kind, category, amount, note, date, now))
        return cur.lastrowid


def delete_record(rid: int) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM records WHERE id=?", (rid,))


def list_records(month: Optional[str] = None) -> List[sqlite3.Row]:
    """month 形如 '2026-12'；为 None 时返回全部，按日期倒序。"""
    sql = "SELECT * FROM records"
    args: Tuple = ()
    if month:
        sql += " WHERE substr(date,1,7)=?"
        args = (month,)
    sql += " ORDER BY date DESC, id DESC"
    with get_conn() as conn:
        return conn.execute(sql, args).fetchall()


def month_summary(month: str) -> Tuple[float, float]:
    """返回 (总支出, 总收入)。"""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT kind, COALESCE(SUM(amount),0) AS total FROM records"
            " WHERE substr(date,1,7)=? GROUP BY kind", (month,)).fetchall()
    expense = income = 0.0
    for r in row:
        if r["kind"] == "expense":
            expense = r["total"]
        else:
            income = r["total"]
    return expense, income


def category_breakdown(month: str, kind: str) -> List[Tuple[str, float]]:
    """按分类汇总某月某类的金额，降序返回 [(分类, 金额)]。"""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT category, SUM(amount) AS total FROM records"
            " WHERE substr(date,1,7)=? AND kind=?"
            " GROUP BY category ORDER BY total DESC", (month, kind)).fetchall()
    return [(r["category"], r["total"]) for r in rows]


def monthly_trend(months: int = 6) -> List[Tuple[str, float, float]]:
    """最近 N 个月的 (月份, 支出, 收入)。"""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT substr(date,1,7) AS m, kind, SUM(amount) AS total"
            " FROM records GROUP BY m, kind ORDER BY m DESC LIMIT ?",
            (months * 2,)).fetchall()
    bucket = {}
    for r in rows:
        m = bucket.setdefault(r["m"], [0.0, 0.0])
        if r["kind"] == "expense":
            m[0] = r["total"]
        else:
            m[1] = r["total"]
    result = [(m, v[0], v[1]) for m, v in bucket.items()]
    result.sort()
    return result[-months:]
