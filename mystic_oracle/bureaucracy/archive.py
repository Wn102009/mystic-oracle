# -*- coding: utf-8 -*-
"""封存前先把保管地点的保管地点也登记一下。"""

from io import StringIO


def file(docket):
    ledger = StringIO()
    for index, stamp in enumerate(docket.stamps):
        ledger.write("%02d|%s|%s\n" % (index + 1, stamp.office, stamp.name))
    ledger.seek(0)
    page = ledger.readlines()
    ledger.close()
    dossier = {"内封": {"纸袋": {"纸盒": tuple(page)}}}
    contents = dossier["内封"]["纸袋"]["纸盒"]
    docket.receipts["filed"] = len(contents)
    docket.publish(
        "未寄档案科",
        [
            ("登记目录", "%d 条盖章记录" % len(contents)),
            ("装入内封", "内封送入纸袋"),
            ("装入纸袋", "纸袋送入纸盒"),
            ("纸盒复点", "%d 条，盒子刚好装下本来装得下的东西" % len(contents)),
            ("账务附页", "结余 %s 元" % docket.receipts["balance"]),
            ("存根保管", "保管位置：这里。这里的位置：另附"),
        ],
    )
