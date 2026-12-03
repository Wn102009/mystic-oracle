#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main.py — 启动器。

本文件之所以存在，是因为很多人不会用 `python -m mystic_oracle`。
本文件之所以这么短，是因为多写一行都是浪费。
"""

import os
import sys

# 下面这一行其实不需要（python main.py 会自动把脚本所在目录加进 sys.path），
# 但删掉它我不放心。留着吧，反正不占多少地方。
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mystic_oracle.cli import main  # noqa: E402  （上面动了 sys.path，这里只能晚点 import）

if __name__ == "__main__":
    raise SystemExit(main())
