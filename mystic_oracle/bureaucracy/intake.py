# -*- coding: utf-8 -*-
"""大厅前台。登记长度、队伍，以及队伍的副本。"""


def register(docket):
    question = docket.active.question
    carbon = docket.active.carbon_copy("复印件收件窗口")
    queue = ("预登记", "正式登记", "登记登记")
    first, second, third = queue
    docket.receipts["queue"] = (third, first, second)
    docket.publish(
        "收件科",
        [
            ("预约叫号", first),
            ("复约叫号", second),
            ("叫号备案", third),
            ("问句计长", "%d 字符，按字符计费，收费为零" % len(question)),
            ("复印核对", "副本与原件一致：%s" % (carbon.question == question)),
            ("排队复核", "队长是 %d，窗口数是 1" % len(queue)),
        ],
    )
