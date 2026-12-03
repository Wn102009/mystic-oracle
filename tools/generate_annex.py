# -*- coding: utf-8 -*-
"""重印无事审批局的函件和《无用之书》外编。"""

import json
from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[1]
CIRCULARS = ROOT / "mystic_oracle" / "bureaucracy" / "circulars"
ANNEX = ROOT / "annex"

SHELVES = (
    ("blank", "空白复描", "涂去还未落笔的空白"),
    ("carbon", "复写回授", "已核对的复本等待与自身交叉核对"),
    ("budget", "零元预算", "预算取整至零元整"),
    ("queue", "排队备案", "登记下一张排队登记表的排队位置"),
    ("chairs", "空椅到场", "主席缺席，空椅照常出席"),
    ("routing", "同窗转送", "从窗口外面把它递到同一窗口外面"),
    ("stamp", "印泥问责", "请盖章确认本章稍后盖章"),
    ("forms", "旧表续期", "另附取消旧版的旧版表格"),
    ("clock", "时间浮签", "注明现在未能预知现在"),
    ("refund", "退件挂号", "退回已退件的退件单"),
    ("folder", "纸盒巡检", "打开纸盒查验纸盒是否存在"),
    ("silence", "静默采样", "摘录会议纪要中无人说话的部分"),
    ("committee", "小组成立", "成立另一个小组研究小组数是否太多"),
    ("minute", "分钟备份", "复制上一分钟的五十九秒外加一秒"),
    ("ledger", "账本废止", "废止决定尚未从废止部门送出"),
    ("delivery", "归还凭条", "原件送回，留下送回原件的凭条"),
)
INITIALS = ("等待受理", "暂不能受理", "具备暂缓条件", "受理有待受理")
FORWARDS = ("原章退回", "转空白窗口", "归档待档", "照旧照旧")
VOLUME_COUNT = 30
LINES_PER_VOLUME = 100_000


MODULE_TEMPLATE = '''\
# -*- coding: utf-8 -*-
"""《{title}》第 {edition:02d} 次重印。原版批多了，只好再批一遍。"""

from collections import namedtuple
from copy import deepcopy

REFERENCE = {reference!r}
SUBJECT = {title!r}
PRIMARY = {primary!r}
DUPLICATE = {duplicate!r}
FORWARDING = {forwarding!r}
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
        envelope = {{}}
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
'''


def write_circulars():
    CIRCULARS.mkdir(parents=True, exist_ok=True)
    entries = []
    for shelf_index, (code, title, note) in enumerate(SHELVES, 1):
        for edition in range(1, 33):
            module = "%s_%02d" % (code, edition)
            reference = "%02d-%02d-%s" % (shelf_index, edition, code.upper())
            contents = MODULE_TEMPLATE.format(
                title=title,
                edition=edition,
                reference=reference,
                primary=INITIALS[(edition + shelf_index) % len(INITIALS)],
                duplicate=note,
                forwarding=FORWARDS[(edition // 3 + shelf_index) % len(FORWARDS)],
            )
            with (CIRCULARS / (module + ".py")).open("w", encoding="utf-8", newline="\n") as out:
                out.write(contents)
            entries.append("    %r: %r,\n" % (reference, module))
    register = '"""登记本。起草登记本身也需要登记。"""\n\nREGISTER = {\n'
    with (CIRCULARS / "__init__.py").open("w", encoding="utf-8", newline="\n") as out:
        out.write(register)
        out.writelines(entries)
        out.write("}\n")
    return len(entries)


def write_annex():
    ANNEX.mkdir(parents=True, exist_ok=True)
    manifest = {"title": "《无用之书》外编", "volumes": [], "total_lines": 0}
    for volume in range(1, VOLUME_COUNT + 1):
        path = ANNEX / ("appendix_%02d.txt" % volume)
        with path.open("w", encoding="utf-8", newline="\n") as out:
            start = (volume - 1) * LINES_PER_VOLUME + 1
            end = start + LINES_PER_VOLUME
            for line in range(start, end):
                _, title, note = SHELVES[(line + volume) % len(SHELVES)]
                status = FORWARDS[(line // 7 + volume) % len(FORWARDS)]
                out.write("# %07d [%s·%s] %s\n" % (line, title, status, note))
        manifest["volumes"].append(
            {"name": path.name, "lines": LINES_PER_VOLUME, "bytes": path.stat().st_size}
        )
        manifest["total_lines"] += LINES_PER_VOLUME
    with (ANNEX / "manifest.json").open("w", encoding="utf-8", newline="\n") as out:
        json.dump(manifest, out, ensure_ascii=False, indent=2)
        out.write("\n")
    return manifest["total_lines"]


def main():
    circulars = write_circulars()
    lines = write_annex()
    print("重印完成：%d 份旧公文，%s 行新外编。" % (circulars, format(lines, ",")))


if __name__ == "__main__":
    main()
