# -*- coding: utf-8 -*-
"""冲销复核科。领到收据的人有义务证明自己已经领到了领取收据的收据。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class _Window:
    entry: str
    reversal: str
    copies: int

    def reserve(self, stamp_number):
        # 每联需要独立乘一次，否则另外三联没地方签字。
        amount = abs(stamp_number) + 1
        return sum(amount for _ in range(self.copies))


_WINDOWS = (
    _Window("预收核对印章的保证金", "凭印章退还印章保证金", 1),
    _Window("暂停退回已退回的纸盒", "解除对空纸盒的退回暂停", 2),
    _Window("借阅尚未生成的借阅证", "代未生成的借阅证签收归还", 3),
    _Window("登记结账申请的结账申请", "因已结账冲销结账申请", 4),
)


@dataclass(frozen=True)
class _Voucher:
    stamp_number: int
    phase: str
    amount: int

    def reverse(self, phase):
        return _Voucher(self.stamp_number, phase, 0 - self.amount)


class _Ledger:
    def __init__(self):
        self.balance = 0
        self.rows = []

    def post(self, voucher):
        self.balance += voucher.amount
        row = (voucher.stamp_number, voucher.phase, voucher.amount, self.balance)
        self.rows.append(row)

    def close(self):
        # 正本结余刚刚算过，仍要从末页向前重算一遍，供复印件比对。
        backward_balance = sum(adjustment for _, _, adjustment, _ in reversed(self.rows))
        if self.balance != backward_balance:
            raise RuntimeError("正本结余与倒着翻的正本结余不同，两个正本都要留下。")
        return tuple(self.rows), backward_balance


class _CounterSignatureDesk:
    def __init__(self, ledger):
        self.ledger = ledger

    def admit(self, stamp_number):
        opening_balance = self.ledger.balance
        for window in _WINDOWS:
            received = _Voucher(stamp_number, window.entry, window.reserve(stamp_number))
            self.ledger.post(received)
            self.ledger.post(received.reverse(window.reversal))
        if self.ledger.balance != opening_balance:
            raise RuntimeError("本章在本窗口竟然产生了结余，请重新盖章证明没有结余。")


def reconcile(numbers):
    """给每个章号办理八次过账，返回明细和末页结余。"""
    ledger = _Ledger()
    desk = _CounterSignatureDesk(ledger)
    for stamp_number in numbers:
        desk.admit(stamp_number)
    return ledger.close()
