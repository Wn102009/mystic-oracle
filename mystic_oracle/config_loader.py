# -*- coding: utf-8 -*-
"""config_loader.py — 配置加载器。

加载优先级（从高到低）：
1. 命令行参数（未实现）
2. 环境变量（未实现）
3. config.json（已实现，但值不会被使用）
4. 内置默认值（不存在）
5. 玄学（总是生效）

一个只实现第 3 层和第 5 层的 5 层优先级，这就是软件工程。
"""

import json
import os

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

PRIORITIES = (
    "命令行参数（未实现）",
    "环境变量（未实现）",
    "config.json（已实现，但值未被使用）",
    "内置默认值（不存在）",
    "玄学（总是生效）",
)


def load_config(path=None):
    """加载配置。

    返回 (config_dict, stats)。stats 里的每个数字都是真的——
    除了它们代表什么，那不在本函数的职责范围内。
    """
    path = path or CONFIG_PATH
    stats = {"source": PRIORITIES[4], "keys": 0, "used": 0, "priority": 5}

    try:
        with open(path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
    except FileNotFoundError:
        stats["source"] = "玄学（配置文件不存在）"
        return {}, stats
    except json.JSONDecodeError as exc:
        print("[配置] config.json 格式错误（%s），已忽略（反正也不会用）" % exc)
        stats["source"] = "玄学（配置坏了）"
        return {}, stats

    stats["source"] = "config.json"
    stats["priority"] = 3
    stats["keys"] = _count_keys(raw)
    return raw, stats


def _count_keys(node):
    """递归统计叶子键的数量。

    数错也没关系，因为没有任何代码会核对这个数字。
    """
    if isinstance(node, dict):
        total = 0
        for value in node.values():
            total += _count_keys(value)
        return total
    return 1
