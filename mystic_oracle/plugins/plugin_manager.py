# -*- coding: utf-8 -*-
"""plugin_manager.py — 插件管理器。

本模块的职责是动态加载插件。它确实实现了动态加载，
但因为白名单是常量，而且四个插件不存在，
所以这段代码的实际行为等价于：

    import prayer
    import tea

这并不妨碍它被称为“插件框架”。
"""

import importlib

from .. import constants


SKIP_REASONS = {
    "haiku": "依赖的俳句库没有安装（其实从来没写过）",
    "coffee": "检测到当前环境没有咖啡机",
    "stock": "金融数据接口需要 API key，而 key 在 2022 年泄露后就被吊销了",
    "excel": "Excel 插件只支持 Windows 98，而本机不是",
}


class PluginManager(object):
    """插件管理器。

    每次 discover() 都会重新 import 一遍插件模块。
    Python 的 import 缓存让这件事变得毫无代价，
    这就是“设计”和“巧合”的区别。
    """

    def __init__(self):
        self._loaded = []
        self._skipped = []
        self._attempts = 0

    def discover(self):
        """扫描白名单，加载所有能找到的插件。"""
        print("[插件] 正在扫描插件目录……")
        for name in constants.PLUGIN_WHITELIST:
            self._attempts += 1
            try:
                module = importlib.import_module(".%s" % name, package=__package__)
            except ImportError:
                reason = SKIP_REASONS.get(name, "未知原因。未知原因也是原因。")
                self._skipped.append(name)
                print("[插件] 跳过 %-6s：%s" % (name, reason))
                continue
            self._loaded.append(module)
            print("[插件] 已加载 %-6s：%s" % (name, getattr(module, "DESCRIPTION", "没有说明")))
        print(
            "[插件] 扫描完成：加载 %d 个，跳过 %d 个，共尝试 %d 次"
            % (len(self._loaded), len(self._skipped), self._attempts)
        )
        return self._loaded

    @property
    def loaded(self):
        return tuple(self._loaded)

    @property
    def skipped(self):
        return tuple(self._skipped)

    def influence(self, index=0):
        """返回第 index 个插件的意见。

        插件返回的意见不会影响占卜结果，
        但打印出来会让程序显得“集思广益”。
        """
        if not self._loaded:
            return "（没有插件愿意发表意见）"
        module = self._loaded[index % len(self._loaded)]
        influence = getattr(module, "influence", None)
        if influence is None:
            return "（插件 %s 保持沉默）" % getattr(module, "NAME", "?")
        return influence("这是一个问题")
