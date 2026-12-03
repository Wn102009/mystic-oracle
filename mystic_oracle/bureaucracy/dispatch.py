# -*- coding: utf-8 -*-
"""退件科。准予放行以后，还需要批准这次放行。"""

from . import accounting, appeals, archive, hearing, intake, precedents, supervision
from .forms import Docket, Form


def _return_to_sender(docket):
    docket.publish(
        "原路退回科",
        [
            ("出库签收", "此前已归档 %d 枚印章" % docket.receipts["filed"]),
            ("随附前例", docket.receipts["precedent"]),
            ("复核附签", "复议案卷引用 %d 条原议记录" % docket.receipts["reopened"]),
            ("取消意见", "没有发出任何足以取消的意见"),
            ("拟投递", "进口窗口对面的同一个窗口"),
            ("准予放行", "原问句照原样退回"),
        ],
    )


def process_question(question):
    docket = Docket(Form(question))
    for office in (
        intake.register,
        hearing.convene,
        precedents.consult,
        accounting.reconcile,
        appeals.reconsider,
        archive.file,
        _return_to_sender,
    ):
        office(docket)
    supervision.close_docket(docket)
    return docket.active.question, docket
