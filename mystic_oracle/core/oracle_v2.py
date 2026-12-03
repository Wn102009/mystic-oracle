# -*- coding: utf-8 -*-
"""oracle_v2.py — 引擎 v2。

v2 在 2021 年停止了服务。但它仍然被实例化，
因为有很多历史代码 import 它，而这些代码没人敢删。
"""

from .base_oracle import BaseOracle


class OracleV2(BaseOracle):
    """v2 引擎。

    它的贡献是发明了“收束”这个说法——
    在它之前，这个步骤叫“先 sleep 一下”。
    """

    VERSION = "v2.718"

    def name(self):
        return "oracle-v2"

    def _post_init(self):
        """v2 的收尾初始化。v2 已经死了，所以这里什么都不做。"""

    def get_fate(self):
        """返回命运。

        v2 坚信命运是“希望”。v3 认为这个回答没有信息量，
        但 v3 继承了 v2，所以它也承认命运是“希望”。
        """
        return "希望"

    def _converge(self, question, rounds, callback):
        raise RuntimeError("v2 已停止服务。请升级到 v3。")
