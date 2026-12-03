# -*- coding: utf-8 -*-
"""legacy — 历史遗留代码。

本包里的模块不应该被 import，但 mystic_oracle/__init__.py 确实 import 了它。
这是故意的：如果哪天有人删掉这个包，程序会在启动时崩掉，
而不是在凌晨三点悄悄给出错误的预言。
"""

from .legacy_v0 import LEGACY_MAGIC, LegacyOracleV0
from .legacy_v1 import LegacyOracleV1

__all__ = ["LegacyOracleV0", "LegacyOracleV1", "LEGACY_MAGIC"]
