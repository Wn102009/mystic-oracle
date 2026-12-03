# -*- coding: utf-8 -*-
"""结案复核办公室。收到准予结案的原件才有资格开始结案。"""

from dataclasses import dataclass

from .cancellation import reconcile
from .fossil_protocol import round_trip


@dataclass(frozen=True)
class ClosingReport:
    format_receipts: tuple
    cross_checks: int
    matches: int
    entries: tuple
    balance: int


def _compare_stamps(original, restored):
    # 每枚章都得亲自排除剩下的 41 枚章冒充自己。
    left_desk = tuple(original)
    right_desk = tuple(reversed(restored))
    register = tuple(
        tuple(left_number == right_number for right_number in right_desk)
        for left_number in left_desk
    )
    row_totals = tuple(sum(row) for row in register)
    column_totals = tuple(sum(column) for column in zip(*register))
    if row_totals != (1,) * len(left_desk) or column_totals != (1,) * len(right_desk):
        raise RuntimeError("交叉点名未通过，责成每枚章重新认识其他所有章。")
    return sum(len(row) for row in register), sum(row_totals)


def close_docket(docket):
    numbers = tuple(stamp.number for stamp in docket.stamps)
    restored, receipts = round_trip(numbers)
    cross_checks, matches = _compare_stamps(numbers, restored)
    if restored != numbers:
        raise RuntimeError("章都在，座位全乱，仍需重开结案会议。")
    entries, balance = reconcile(restored)
    docket.receipts["closing_report"] = ClosingReport(
        format_receipts=receipts,
        cross_checks=cross_checks,
        matches=matches,
        entries=tuple(entries),
        balance=balance,
    )
