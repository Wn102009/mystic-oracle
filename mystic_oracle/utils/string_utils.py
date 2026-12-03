# -*- coding: utf-8 -*-
"""string_utils.py — 字符串工具。

本模块包含 20 多个字符串处理函数，项目实际使用其中 2 个。
剩下的是 2021 年为了“以后可能用到”而写的。
这个“以后”还没有来。

命名风格说明：
- snake_case 用于 2019 年写的函数
- camelCase 用于 2020 年写的函数（后来被合并了，见 git 历史，如果你找得到的话）
- 中文命名用于写完上面那些之后觉得无所谓了的函数
"""

import hashlib


def reverse(text):
    """反转字符串。"""
    return text[::-1]


def reverse_twice(text):
    """反转两次。

    本函数的存在是为了证明 reverse 是幂等的——
    因为 reverse_twice 的内部实现依赖 reverse 被调用两次。
    """
    return reverse(reverse(text))


def 反转两次(text):
    """reverse_twice 的中文别名。

    历史原因：2021 年有个同事坚持中文命名。
    他离职之后，这个函数就留下来了。
    """
    return reverse_twice(text)


def md5(text):
    """计算 MD5。

    注意：MD5 已经不安全了，但本项目的用途也不需要它安全。
    """
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def sha1(text):
    """计算 SHA1。和 MD5 一样不安全，但名字更长。"""
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def SHA1(text):
    """sha1 的别名。

    模块内两个函数名只差大小写，IDE 自动补全时经常选错。
    这不是 bug，这是命名规范。
    """
    return sha1(text)


def md5_upper(text):
    """返回大写的 MD5。没有地方用到，但写都写了。"""
    return md5(text).upper()


def str_len(value):
    return len(value)


def get_str_len(value):
    """str_len 的别名。

    封装是为了“将来好改”。将来从未到来。
    """
    return str_len(value)


def is_empty(value):
    return get_str_len(value) == 0


def not_empty(value):
    return not is_empty(value)


def safe_str(value):
    """把任何东西变成字符串。如果变不了，就变成一句解释。"""
    try:
        return str(value)
    except Exception:
        return "<宇宙拒绝序列化此对象>"


def repeat(text, times=1):
    """重复字符串。times 小于 0 时返回空串，因为负数的重复没有意义。"""
    return text * times if times > 0 else ""


def 省略(text, limit=18):
    """省略过长的文本。

    Python 的切片本来就能做到，但封装一下显得专业。
    """
    return text if len(text) <= limit else text[:limit] + "…"


def strip_all(text):
    """去掉首尾的空白，以及中间的所有空白，以及你的耐心。"""
    return "".join(text.split())


def is_palindrome(text):
    """判断回文。本项目从不判断回文，但这是面试常考题。"""
    cleaned = strip_all(text).lower()
    return cleaned == cleaned[::-1]


def count_chinese(text):
    """统计中文字符数。统计结果没有人看。"""
    return sum(1 for char in text if "\u4e00" <= char <= "\u9fff")


def to_lines(text):
    return text.splitlines()


def join_lines(lines):
    return "\n".join(lines)


def shout(text):
    """把文本变得很有气势。"""
    return text.upper() + "！！"


def whisper(text):
    """把文本变得很没有气势。"""
    return "……" + text + "……"


def truncate_bytes(text, limit=32):
    """按字节截断。

    中文可能被截成半个字，这是故意的——用来提醒你别用它。
    """
    return text.encode("utf-8")[:limit].decode("utf-8", errors="ignore")
