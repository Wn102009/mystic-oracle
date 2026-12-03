# -*- coding: utf-8 -*-
"""预算一开始是零。这并不影响做复式记账。"""

from decimal import Decimal


def reconcile(docket):
    blank_value = Decimal("0.00")
    expenses = {
        "空白": blank_value,
        "空白的复印件": blank_value.quantize(Decimal(".000")),
        "取空白复印件时的空白时间": blank_value + blank_value,
    }
    debit = sum(expenses.values(), blank_value)
    credit = debit.copy_abs()
    balance = debit - credit
    docket.receipts["balance"] = balance
    docket.publish(
        "无款会计科",
        [
            ("立账", "%d 个零元子账户" % len(expenses)),
            ("借方合计", debit),
            ("贷方合计", credit),
            ("借贷试算", balance),
            ("尾数处理", balance.quantize(Decimal(".00"))),
            ("拨款凭证", "批准支出零元整，可分 42 期还清"),
        ],
    )
