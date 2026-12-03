# -*- coding: utf-8 -*-
"""表格印刷科。所有复写联都比原件更像原件。"""

import base64
import json
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Form:
    question: str
    routing: str = "等待等待"
    copies: int = 0

    def carbon_copy(self, routing):
        original_bytes = self.question.encode("utf-8", errors="surrogatepass")
        wrapped_question = base64.b64encode(original_bytes).decode("ascii")
        wire = json.dumps(
            {"question": wrapped_question, "routing": routing, "copies": self.copies + 1}
        )
        envelope = json.loads(wire)
        unwrapped_question = base64.b64decode(envelope["question"])
        envelope["question"] = unwrapped_question.decode("utf-8", errors="surrogatepass")
        return Form(**envelope)


@dataclass(frozen=True)
class Stamp:
    office: str
    name: str
    note: str
    number: int
    copy: int


@dataclass
class Docket:
    active: Form
    stamps: list = field(default_factory=list)
    receipts: dict = field(default_factory=dict)

    def publish(self, office, decisions):
        self.active = self.active.carbon_copy(office)
        for name, note in decisions:
            self.stamps.append(
                Stamp(office, name, str(note), len(self.stamps) + 1, self.active.copies)
            )

    def office_count(self, office):
        return sum(stamp.office == office for stamp in self.stamps)

    def receipt_lines(self):
        return [
            "%02d. [%s · 第 %d 联] %s ｜ %s"
            % (stamp.number, stamp.office, stamp.copy, stamp.name, stamp.note)
            for stamp in self.stamps
        ]
