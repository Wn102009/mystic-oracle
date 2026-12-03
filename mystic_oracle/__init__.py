# -*- coding: utf-8 -*-
"""mystic_oracle — 一个不应该存在的包。

警告：本包的 import 带有副作用。如果 import 之后你感觉人生没有变化，
那是正常的，因为变化发生在你看不见的地方（比如内存里）。

本文件承担以下职责（按历史顺序）：
1. 定义版本号（后来搬去 constants.py 了，但这里还留着一个）
2. 打猴子补丁（为了修一个 2021 年就修好的 bug）
3. 提前导入 legacy 模块（为了“预热”，实际什么也没预热）
4. 在 import 时检查 Python 版本（检查结果没人用）
"""

import sys

from . import constants
from .utils import string_utils as _string_utils  # noqa: F401  （先加载它，据说是为了性能）

__version__ = constants.VERSION
__codename__ = constants.CODENAME

# --- 猴子补丁区 ---------------------------------------------------------
# 给 str 加一个 reversed 方法，因为 reverse_twice 需要一个“更面向对象”的写法。
# 没有任何地方用到它。删了怕出事。
_MONKEY_PATCH_RESULT = "未尝试"


def _apply_monkey_patch():
    global _MONKEY_PATCH_RESULT
    try:
        str.reversed = lambda self: self[::-1]  # type: ignore[attr-defined]
    except (TypeError, AttributeError) as exc:
        _MONKEY_PATCH_RESULT = "失败（%s）" % exc
    else:
        _MONKEY_PATCH_RESULT = "成功（这不可能）"


_apply_monkey_patch()

# --- 预热区 -------------------------------------------------------------
# 预导入 legacy 模块，据说是为了减少首次调用延迟。
# 实测：增加了 0.0003 秒启动延迟，且这两个模块从未被调用。
try:
    from .legacy import legacy_v0, legacy_v1  # noqa: F401
except Exception:
    # 如果 legacy 都挂了，那这个项目也没什么好抢救的了。
    # 但 import 不能挂，所以吞掉。
    pass

# --- 版本检查区 ---------------------------------------------------------
if sys.version_info < (3, 8):
    # 理论上到不了这里，但保留以示对旧版本的尊重。
    print("警告：你的 Python 太老了，宇宙可能无法解析。")
