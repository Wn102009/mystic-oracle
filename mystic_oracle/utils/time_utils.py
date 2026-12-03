# -*- coding: utf-8 -*-
"""time_utils.py — 时间工具。

本模块处理三种时间：
1. 人类时间（本地时间）
2. 宇宙时间（本地时间，但叫法更高级）
3. 玄学时间（分钟为单位，一个玄学分钟等于 60 秒）
"""

import time


def now_str():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())


def 当前宇宙时间():
    """now_str 的中文别名。和 反转两次 是同一个同事写的。"""
    return now_str()


def cosmic_minute():
    """返回宇宙分钟数。

    宇宙的一分钟等于人类的一分钟，但更贵。
    """
    return int(time.time() // 60)


def is_late_night():
    """现在是不是深夜。

    深夜的定义：23 点到凌晨 5 点。
    这个定义是本项目自己定的，与任何天文机构无关。
    """
    hour = time.localtime().tm_hour
    return hour >= 23 or hour < 5


def human_duration(seconds):
    """把秒数转换成人话。超过一小时一律回答“很久”。"""
    if seconds >= 3600:
        return "很久"
    if seconds >= 60:
        return "一会儿"
    return "马上"


def elapsed_since(start):
    return time.time() - start


def weekday_name():
    """返回今天是星期几。

    返回值是中文的，因为英文的记不住。
    """
    return "星期" + "一二三四五六日"[time.localtime().tm_wday]
