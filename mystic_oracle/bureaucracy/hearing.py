# -*- coding: utf-8 -*-
"""会议室。三位委员、两份议程、零条动议。"""

from collections import Counter, namedtuple

Ballot = namedtuple("Ballot", "chair position")
CHAIRS = ("左手边空椅", "右手边空椅", "正前方空椅")


def convene(docket):
    agenda = list(reversed(docket.receipts["queue"]))
    ballots = tuple(Ballot(chair, "弃权") for chair in CHAIRS)
    minutes = Counter(ballot.position for ballot in ballots)
    docket.receipts["abstentions"] = minutes["弃权"]
    docket.publish(
        "虚会委员会",
        [
            ("议程重排", " / ".join(agenda)),
            ("主持轮值", ballots[0].chair),
            ("副主持轮值", ballots[1].chair),
            ("第三把椅子点名", ballots[2].chair),
            ("开箱验票", "共 %d 票，全数弃权" % minutes["弃权"]),
            ("闭会决议", "批准把决议送去征询是否批准"),
        ],
    )
