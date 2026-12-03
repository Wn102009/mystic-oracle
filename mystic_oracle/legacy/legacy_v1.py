# -*- coding: utf-8 -*-
"""legacy_v1.py — v1。

v1 于 2020 年上线，于 2021 年被 v2 取代。
取代它的那个 commit 删除了 400 行代码，加了 600 行注释。
净增 200 行。这就是“重构”。
"""


class LegacyOracleV1(object):
    """v1 引擎。

    它还在，因为没人敢删。
    """

    VERSION = "v1.0.3"

    def predict(self, question):
        """预言。

        返回一句 v1 的遗言。v1 已停止服务，但它不承认。
        """
        return "（v1 已停止服务。）"

    def migrate_to_v2(self):
        """迁移到 v2。

        迁移过程需要人工干预，而那个人已经离职了。
        """
        raise RuntimeError("迁移失败：目标版本 v2 不接受没有 GitHub 账号的人。")
