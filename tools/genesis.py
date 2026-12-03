#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""genesis.py — 《无用之书》生成器。

用法：
    python tools/genesis.py                     # 30 卷 × 100,000 行
    python tools/genesis.py --lines 1000        # 每卷 1,000 行（意思一下）
    python tools/genesis.py --out D:/别的地方    # 换个地方存放

为什么是注释而不是代码？
    注释不会被执行，不会被导入，也不会占用内存。
    一个人手写 300 万行会崩溃；一个循环写 300 万行只需要几十秒。

为什么叫“无用之书”？
    因为它确实无用。但无用本身也是一种用途——
    它让 wc -l 的输出显得很壮观。

注意：
    生成器本身有上限（--lines 最大 1,000,000，--volumes 最大 100），
    超过上限会被拒绝。宇宙可以荒诞，磁盘不行。
"""

import argparse
import datetime
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mystic_oracle import phrases  # noqa: E402

HEADER = [
    "# -*- coding: utf-8 -*-",
    "# 《无用之书》第 {volume:02d} 卷 / 共 {volumes} 卷",
    "# 本卷共 {lines:,} 行，全部是注释。没有函数，没有类，也没有用途。",
    "# 如果你正在阅读这段文字，请立即停止，去做点别的事。",
    "#",
    "#",
]
FOOTER = "# （本卷完。没有下一卷了。顺便说，一共 {volumes} 卷。）"


def _compose_line(number, volume_no):
    """拼一行注释。

    每一行都由“主体 + 动词 + 事件”拼成，组合数 18 × 6 × 16 = 1728，
    但行号是从 1 到 300 万的全局编号，所以每一行都是唯一的——
    或者说，每一行都以为自己是唯一的。
    """
    subject = phrases.SUBJECTS[(number + volume_no) % len(phrases.SUBJECTS)]
    verb = phrases.VERBS[(number // 3 + volume_no) % len(phrases.VERBS)]
    event = phrases.EVENTS[(number // 7 + volume_no) % len(phrases.EVENTS)]
    return "# %07d %s%s%s" % (number, subject, verb, event)


def _volume_text(volume_no, lines, volumes):
    """生成一整卷文本，行数精确等于 lines。"""
    header = [
        line.format(volume=volume_no, volumes=volumes, lines=lines)
        for line in HEADER
    ]
    body_count = lines - len(header) - 1
    start = (volume_no - 1) * body_count + 1
    body = (_compose_line(start + offset, volume_no) for offset in range(body_count))
    footer = FOOTER.format(volumes=volumes)
    return "\n".join([*header, *body, footer]) + "\n"


def generate(out_dir, lines_per_volume, volumes, quiet=False):
    """生成全书，返回清单（manifest）。"""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    started = time.time()
    manifest = {
        "generator": "tools/genesis.py",
        "generated_at": None,
        "encoding": "utf-8",
        "volumes": [],
        "total_lines": 0,
        "total_bytes": 0,
        "elapsed_seconds": 0.0,
    }
    for volume_no in range(1, volumes + 1):
        text = _volume_text(volume_no, lines_per_volume, volumes)
        name = "volume_%02d.py" % volume_no
        path = out_dir / name
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        size = path.stat().st_size
        manifest["volumes"].append(
            {"name": name, "lines": lines_per_volume, "bytes": size}
        )
        manifest["total_lines"] += lines_per_volume
        manifest["total_bytes"] += size
        if not quiet:
            print(
                "[生成] 卷 %02d/%02d · %s 行 · %.1f MB · 累计 %.1f 秒"
                % (
                    volume_no,
                    volumes,
                    format(lines_per_volume, ","),
                    size / 1048576,
                    time.time() - started,
                )
            )
    manifest["generated_at"] = datetime.datetime.now().isoformat(timespec="seconds")
    manifest["elapsed_seconds"] = round(time.time() - started, 1)
    with open(out_dir / "manifest.json", "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="生成《无用之书》。它没有内容，只有行数。"
    )
    parser.add_argument("--lines", type=int, default=100_000, help="每卷行数（默认 100000）")
    parser.add_argument("--volumes", type=int, default=30, help="卷数（默认 30）")
    parser.add_argument("--out", default=str(ROOT / "void"), help="输出目录（默认项目内 void/）")
    parser.add_argument("--quiet", action="store_true", help="不打印每卷进度")
    args = parser.parse_args(argv)

    if args.lines < 8:
        parser.error("每卷至少 8 行，不然连页眉和页脚都放不下")
    if args.lines > 1_000_000:
        parser.error("每卷最多 1,000,000 行。再多就不是荒诞，是失控")
    if not 1 <= args.volumes <= 100:
        parser.error("卷数必须在 1 到 100 之间。宇宙有边界，磁盘也有")

    out_dir = Path(args.out)
    print(
        "[生成] 准备向 %s 写入 %d 卷 × %s 行 = %s 行。"
        % (
            out_dir,
            args.volumes,
            format(args.lines, ","),
            format(args.lines * args.volumes, ","),
        )
    )
    manifest = generate(out_dir, args.lines, args.volumes, quiet=args.quiet)
    print()
    print(
        "[生成] 完成：%d 卷 · %s 行 · %.1f MB · 耗时 %.1f 秒"
        % (
            len(manifest["volumes"]),
            format(manifest["total_lines"], ","),
            manifest["total_bytes"] / 1048576,
            manifest["elapsed_seconds"],
        )
    )
    print("[生成] 说明：全部是注释。没有任何一个字节会被执行。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
