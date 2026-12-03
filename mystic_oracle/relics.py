# -*- coding: utf-8 -*-
"""relics.py — 《无用之书》的读者。

《无用之书》一共 300 万行，全部是注释。
本模块负责三件事：

1. 随机抽一行（random_verse）；
2. 真实点数行数（audit_void）——不信任清单，只信任换行符；
3. 判断这本书是否已经生成（load_manifest）。

注意：经卷不是本项目的核心。本项目的核心是签文词库。
经卷只是让 wc -l 的输出显得很壮观。
"""

import json
import random
from pathlib import Path

VOID_DIR = Path(__file__).resolve().parent.parent / "void"
MANIFEST_PATH = VOID_DIR / "manifest.json"


def load_manifest():
    """读取清单。读不到就返回 None，不抛异常。

    这是本模块最稳定的函数：它什么都不保证，所以从不会让人失望。
    """
    try:
        with open(MANIFEST_PATH, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except Exception:
        return None


def void_ready():
    """这本书是否已经存在。"""
    manifest = load_manifest()
    return bool(manifest and manifest.get("volumes"))


def random_verse(rng=None):
    """从 300 万行里随机抽一行。

    为了不把整本书读进内存（那需要 250 MB，而 C 盘装不下），
    这里随机 seek 到一个字节偏移，再读 800 字节，取其中完整的一行。

    这是本模块里唯一有工程含量的地方。请不要告诉别人。
    """
    rng = rng or random
    manifest = load_manifest()
    if not manifest or not manifest.get("volumes"):
        raise RuntimeError("《无用之书》尚未生成。请先运行 python tools/genesis.py")
    volumes = manifest["volumes"]
    index = rng.randrange(len(volumes))
    volume = volumes[index]
    path = VOID_DIR / volume["name"]
    size = path.stat().st_size
    with open(path, "rb") as handle:
        handle.seek(rng.randrange(0, max(1, size - 400)))
        chunk = handle.read(800)
    lines = [
        line
        for line in chunk.decode("utf-8", errors="ignore").splitlines()
        if line.startswith("# ") and line[2:9].isdigit()
    ]
    if not lines:
        raise RuntimeError("抽到的那一页是空的。宇宙偶尔也会这样。")
    raw = rng.choice(lines)
    parts = raw.split(" ", 2)
    number = int(parts[1])
    phrase = parts[2] if len(parts) > 2 else "……"
    return {
        "volume_index": index + 1,
        "volume_name": volume["name"],
        "line_no": number,
        "phrase": phrase,
    }


def audit_void(progress=None):
    """逐字节真实点数《无用之书》。

    方法：按块读取，数 b"\\n" 的个数。这比“按行读取”快得多，
    而且不需要一次性把 250 MB 塞进内存。
    """
    files = sorted(VOID_DIR.glob("volume_*.py"))
    total_lines = 0
    total_bytes = 0
    for index, path in enumerate(files, 1):
        total_bytes += path.stat().st_size
        with open(path, "rb") as handle:
            while True:
                chunk = handle.read(8 * 1024 * 1024)
                if not chunk:
                    break
                total_lines += chunk.count(b"\n")
        if progress is not None:
            progress(index, len(files), total_lines)
    manifest = load_manifest()
    expected = (manifest or {}).get("total_lines")
    return {
        "volumes": len(files),
        "lines": total_lines,
        "bytes": total_bytes,
        "manifest_lines": expected,
        "manifest_ok": expected == total_lines,
    }
