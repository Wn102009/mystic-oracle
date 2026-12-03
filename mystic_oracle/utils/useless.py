# -*- coding: utf-8 -*-
"""useless.py — 无用的计算。

本模块实现了四个算法，全部正确，全部无用。
它们被调用的唯一目的，是让 --verbose 有东西可打印。
"""


def collatz_steps(number):
    """计算考拉兹步数（3n+1 问题）。

    本函数在 --verbose 分支中会被调用，返回值会被丢弃。
    这是本项目对数学界最微小的致敬。
    """
    steps = 0
    n = abs(int(number))
    while n not in (0, 1) and steps < 10000:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        steps += 1
    return steps


def count_until(n):
    """用递归数到 n，以证明递归深度是真实的。

    数到 1000 左右会触发 RecursionError，所以调用方只传很小的数。
    """
    if n <= 0:
        return 0
    return 1 + count_until(n - 1)


def is_prime(n):
    """判断质数。用试除法，因为快的方法我懒得写。"""
    if n < 2:
        return False
    divisor = 2
    while divisor * divisor <= n:
        if n % divisor == 0:
            return False
        divisor += 1
    return True


def 玄学哈希(text):
    """这不是哈希，这是占卜。

    同样的输入永远得到同样的输出，
    所以它比真正的哈希更适合玄学。
    """
    total = 0
    for index, char in enumerate(text):
        total += ord(char) * (index + 1)
    return total % 9973


def do_nothing(*args, **kwargs):
    """什么都不做。

    本函数是全项目最有用的函数，因为它不会出错。
    参数保留是为了向前兼容——向哪个前？不知道。
    """
    return None
