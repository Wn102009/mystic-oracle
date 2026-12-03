# -*- coding: utf-8 -*-
"""历史公文只负责证明另一些历史公文的编号有效。"""

from importlib import import_module

from .circulars import REGISTER


def consult(docket):
    editions = sorted(REGISTER)
    shelf = len(docket.active.question) % len(editions)
    key = editions[shelf]
    module = import_module(".circulars." + REGISTER[key], package=__package__)
    opinion = module.rehear(docket.active.copies)
    docket.receipts["precedent"] = opinion["reference"]
    docket.publish(
        "旧格式兼容科",
        [
            ("目录点册", "%d 份备忘录，现取其一" % len(editions)),
            ("货架寻址", "%d 号槽位" % shelf),
            ("上古文号验明", opinion["reference"]),
            ("封存状态追认", opinion["initial"]),
            ("冗余状态复验", opinion["duplicate"]),
            ("转呈办法", opinion["final"]),
        ],
    )
