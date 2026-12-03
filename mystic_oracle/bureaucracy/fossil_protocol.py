# -*- coding: utf-8 -*-
"""档案格式流转处。编号的最终形态是编号。"""

import csv
import json
import sqlite3
from configparser import ConfigParser
from contextlib import closing
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from io import StringIO
from xml.etree import ElementTree


def _take_json_envelope(numbers):
    envelope = {
        "签收须知": "解封后，须另领一份封口须知。",
        "收件人": "下一张桌子",
        "零件清单": {"章号": list(numbers)},
    }
    wire = json.dumps(envelope, ensure_ascii=False, indent=4).encode("utf-8")
    reopened = json.loads(wire)
    return (
        tuple(reopened["零件清单"]["章号"]),
        "信封重 %d 字节，四格缩进另行报销。" % len(wire),
    )


def _reprint_spreadsheet(numbers):
    with StringIO(newline="") as roll:
        ledger = csv.writer(roll)
        ledger.writerow(("位置", "章号", "本行是否存在"))
        for place, number in enumerate(numbers, 1):
            ledger.writerow((place, number, "兹证明本行确实存在"))
        length = roll.tell()
        roll.seek(0)
        restored = tuple(int(row["章号"]) for row in csv.DictReader(roll))
    return restored, "复写用了 %d 个字符，其中每行都证明了自己存在。" % length


def _freeze_section_settings(numbers):
    booklet = ConfigParser(interpolation=None)
    booklet["导读"] = {
        "编号总数": str(len(numbers)),
        "解释权": "移交下一科追认",
    }
    booklet["章号"] = {
        "第%d位" % index: str(number)
        for index, number in enumerate(numbers, 1)
    }
    with StringIO() as formulary:
        booklet.write(formulary)
        formulary.seek(0)
        inherited_rules = ConfigParser(interpolation=None)
        inherited_rules.read_file(formulary)
    last_row = inherited_rules.getint("导读", "编号总数")
    restored = tuple(
        inherited_rules.getint("章号", "第%d位" % index)
        for index in range(1, last_row + 1)
    )
    return restored, "把 %d 个章号升级成配置项，配置随后立即退役。" % last_row


def _hang_document_tree(numbers):
    registry = ElementTree.Element("docket", {"state": "awaiting-approval-to-wait"})
    pages = ElementTree.SubElement(registry, "pages")
    for index, number in enumerate(numbers, 1):
        entry = ElementTree.SubElement(pages, "stamp", {"leaf": str(index)})
        entry.text = str(number)
    payload = ElementTree.tostring(registry, encoding="utf-8", xml_declaration=True)
    revived = ElementTree.fromstring(payload)
    restored = tuple(int(entry.text) for entry in revived.findall("./pages/stamp"))
    return restored, "树冠合计 %d 个字节，确认每片树叶都在纸上。" % len(payload)


def _receive_internal_mail(numbers):
    routing_slip = EmailMessage(policy=policy.SMTP)
    routing_slip["Subject"] = "转寄下一张退件单"
    routing_slip.set_content("本台仅负责宣读随信附件的文件名。")
    attachment = "\n".join(str(number) for number in numbers).encode("ascii")
    routing_slip.add_attachment(
        attachment,
        maintype="application",
        subtype="octet-stream",
        filename="indoor-post-office.txt",
    )
    routing_slip.set_boundary("INTERNAL_DESK_RETURN_0042")
    wire = routing_slip.as_bytes()
    received = BytesParser(policy=policy.default).parsebytes(wire)
    attachment_copy = next(received.iter_attachments())
    restored = tuple(int(line) for line in attachment_copy.get_content().splitlines())
    return restored, "来回传阅 %d 字节，邮票盖在自己的收据上。" % len(wire)


def _close_database_ticket(numbers):
    rows = [(index, str(number)) for index, number in enumerate(numbers, 1)]
    with closing(sqlite3.connect(":memory:")) as ledger:
        ledger.execute("CREATE TABLE numbered_stamps (place INTEGER PRIMARY KEY, label TEXT)")
        ledger.executemany(
            "INSERT INTO numbered_stamps (place, label) VALUES (?, ?)",
            reversed(rows),
        )
        selected = ledger.execute("SELECT label FROM numbered_stamps ORDER BY place")
        restored = tuple(int(label) for (label,) in selected)
        (pages,) = ledger.execute("PRAGMA page_count").fetchone()
    return restored, "临时书库启用了 %d 页，办完这份回执整库退租。" % pages


_OFFICES = (
    ("JSON 封口科", _take_json_envelope),
    ("CSV 复描科", _reprint_spreadsheet),
    ("INI 祖训科", _freeze_section_settings),
    ("XML 枝叶科", _hang_document_tree),
    ("MIME 室内邮局", _receive_internal_mail),
    ("SQLite 临时藏书室", _close_database_ticket),
)


def round_trip(numbers):
    """顺次翻印六遍，交回原顺序的章号和逐科收据。"""
    current = tuple(numbers)
    receipts = []
    for office, transfer in _OFFICES:
        current, detail = transfer(current)
        receipts.append((office, detail))
    return current, tuple(receipts)
