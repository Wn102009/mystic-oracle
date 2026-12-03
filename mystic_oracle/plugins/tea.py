# -*- coding: utf-8 -*-
"""tea.py — 茶道插件。

本插件不执行任何代码，只是在占卜结果边上提供一杯茶。
这是整个项目里最有用的功能。
"""

NAME = "tea"
DESCRIPTION = "泡一杯茶"


def influence(question):
    """泡茶。温度 85 度，时间 3 分钟，与本问题无关。"""
    return "茶道插件说：先喝口水，再看结果。"
