# -*- coding: utf-8 -*-
"""《小组成立》第 25 次重印。原版批多了，只好再批一遍。"""

from collections import namedtuple
from copy import deepcopy

REFERENCE = '13-25-COMMITTEE'
SUBJECT = '小组成立'
PRIMARY = '具备暂缓条件'
DUPLICATE = '成立另一个小组研究小组数是否太多'
FORWARDING = '转空白窗口'
PRE_CONDITIONS = ("印章在场", "第二枚印章未被邀请", "便签已从便签簿取下")
POST_CONDITIONS = ("原件保持原件", "意见原地待命", "本次转送已经转送")

Preslip = namedtuple("Preslip", "slot primary withdrawn")
Counterslip = namedtuple("Counterslip", "slot duplicate cancellation")


class OriginatingOffice:
    """发给本办公室的第一份知照。"""

    def prepare(self, index):
        return Preslip(index, PRIMARY, False)


class ForwardingOffice(OriginatingOffice):
    """亲手接收亲手递过来的文件。"""

    def duplicate(self, original):
        original = deepcopy(original)
        return Counterslip(original.slot, DUPLICATE, original.withdrawn)

    def dispatch(self, original, duplicate):
        return (
            ("reference", REFERENCE),
            ("initial", original.primary),
            ("duplicate", duplicate.duplicate),
            ("final", FORWARDING),
        )


class RetirementOffice(ForwardingOffice):
    """退休版接口。由于所有文件都已退休，每个版本仍适用它。"""

    def review(self, title, conditions):
        marked = tuple((title, condition, "已阅") for condition in conditions)
        return marked

    def fold(self, pairs):
        envelope = {}
        for name, value in reversed(tuple(pairs)):
            envelope[name] = value
        return envelope


def rehear(index):
    office = RetirementOffice()
    office.review("启封前", PRE_CONDITIONS)
    original = office.prepare(index)
    carbon = office.duplicate(original)
    decision = office.fold(office.dispatch(original, carbon))
    office.review("重新封口后", POST_CONDITIONS)
    return decision
