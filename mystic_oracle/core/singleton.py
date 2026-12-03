# -*- coding: utf-8 -*-
"""singleton.py — 全局状态持有者。

本项目需要保存三种状态：
1. 占卜缓存（一分钟内不重复回答同一个问题）
2. 用户表（从来没有写入过）
3. 宇宙垃圾（用来证明数据库还活着）

它们都保存在一个进程内的 SQLite 数据库里。
进程结束，数据库消失。这被称为“无状态设计”。
"""

import sqlite3
import threading


class GlobalStateHolder(object):
    """全局状态持有者。

    它的名字里有一个 Global，一个 State，一个 Holder，
    三个词都很大，但它实际保存的东西全在内存里，关掉就没了。

    单例实现用了双重检查锁。在 CPython 里，由于 GIL 的存在，
    第二个检查永远不会失败，所以锁是多余的。
    但 2019 年的面试题是这么答的，我们保留传统。
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._ready = False
                    cls._instance = instance
        return cls._instance

    def __init__(self):
        if getattr(self, "_ready", False):
            return
        self._ready = True
        self._access_count = 0
        self._db = sqlite3.connect(":memory:", check_same_thread=False)
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS fate "
            "(id INTEGER PRIMARY KEY AUTOINCREMENT, cache_key TEXT, jitter REAL, created_at TEXT)"
        )
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, credits INTEGER)"
        )
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS cosmic_junk (id INTEGER PRIMARY KEY AUTOINCREMENT, thing TEXT)"
        )
        self._db.execute(
            "INSERT INTO cosmic_junk (thing) VALUES ('一颗被遗忘的陨石'), ('一封没寄出的情书'), ('一个空指针')"
        )
        self._db.commit()

    def remember_fate(self, cache_key, jitter):
        """记住一次占卜。

        这个方法的返回值是 None，但调用方从来不检查它。
        """
        self._access_count += 1
        self._db.execute(
            "INSERT INTO fate (cache_key, jitter, created_at) VALUES (?, ?, datetime('now'))",
            (cache_key, jitter),
        )
        self._db.commit()

    def recall_fate(self, cache_key):
        """回忆一次占卜。找到就返回抖动值，找不到就返回 None。"""
        self._access_count += 1
        row = self._db.execute(
            "SELECT jitter FROM fate WHERE cache_key = ? ORDER BY id DESC LIMIT 1",
            (cache_key,),
        ).fetchone()
        return None if row is None else row[0]

    def count_fate(self):
        """统计占卜次数。"""
        row = self._db.execute("SELECT COUNT(*) FROM fate").fetchone()
        return int(row[0]) if row else 0

    def dump_everything(self):
        """把所有表的内容拍平成一行字符串。

        注意：这个方法的名字叫 dump_everything，但它不会删除任何东西。
        """
        fate_rows = self._db.execute("SELECT COUNT(*) FROM fate").fetchone()[0]
        user_rows = self._db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        junk_rows = self._db.execute("SELECT COUNT(*) FROM cosmic_junk").fetchone()[0]
        return "fate %d 行，users %d 行，cosmic_junk %d 行" % (fate_rows, user_rows, junk_rows)
