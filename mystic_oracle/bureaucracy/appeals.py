# -*- coding: utf-8 -*-
"""复议窗口。接受关于复议窗口为何存在的复议。"""


class FirstReview:
    def report(self, docket):
        return ("现场结论", docket.office_count("虚会委员会"))


class SecondReview(FirstReview):
    def report(self, docket):
        label, count = super().report(docket)
        return (label + "的批复", count)


class ReopenedReview(SecondReview):
    def report(self, docket):
        label, count = super().report(docket)
        return (label + "的重新送达", count)


def reconsider(docket):
    first, second, third = [
        panel().report(docket) for panel in (FirstReview, SecondReview, ReopenedReview)
    ]
    docket.receipts["reopened"] = third[1]
    docket.publish(
        "原议复议科",
        [
            first,
            second,
            third,
            ("异议点计", "异议 0 件，关于异议的意见也为 0 件"),
            ("弃权备案", "%d 次弃权均已按未表决处理" % docket.receipts["abstentions"]),
            ("再复议排期", "排到星期八，届时另行通知"),
        ],
    )
