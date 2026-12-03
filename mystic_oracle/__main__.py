# -*- coding: utf-8 -*-
"""支持 `python -m mystic_oracle`。

其实 `python main.py` 也能用，但 `-m` 看起来更专业。
"""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
