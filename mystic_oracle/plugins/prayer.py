# -*- coding: utf-8 -*-
"""prayer.py — 祈祷插件。

插件的接口约定：必须有 NAME、DESCRIPTION、influence(question)。
influence 的返回值不会影响任何结果，但会被打印出来。
"""

NAME = "prayer"
DESCRIPTION = "向 CPU 祈祷"


def influence(question):
    """向散热器祈祷，愿你今晚不会听见风扇起飞的声音。"""
    return "祈祷插件说：愿你的进程不被 OOM Killer 选中。"
