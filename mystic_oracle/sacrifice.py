# -*- coding: utf-8 -*-
"""sacrifice.py — 向虚空借资源。

设计约束（也是本程序唯一的安全意识）：

1. 所有参数都有上限，超出部分会被 clamp；
2. 每个子进程自带绝对截止时间（deadline），即使父进程被杀，
   它们也会自己死——不会变成没人认领的僵尸进程；
3. Ctrl+C 会立即把所有子进程 terminate 掉；
4. 默认只借 4 个进程 × 10 秒 + 256 MB 内存，
   刚好够你在任务管理器里看一眼，不足以让风扇起飞；
5. 内存用 bytearray 申请，归还时交给引用计数。

如果你觉得“向虚空借资源”这个说法太中二：
原本它叫 ResourceStressDemo，后来改名了，因为那个名字没人愿意运行。
"""

import subprocess
import sys
import time

from . import constants

BURN_SOURCE = r"""
import hashlib
import sys
import time

deadline = float(sys.argv[1])
state = 0
while time.time() < deadline:
    state = (state * 1103515245 + 12345) & 0xFFFFFFFF
    hashlib.md5(str(state).encode()).digest()
"""


def clamp_parameters(seconds=None, processes=None, memory_mb=None):
    """把参数夹进安全范围，返回 (seconds, processes, memory_mb)。

    这个函数的存在是为了让 `--sacrifice 999999` 不会真的运行 11.5 天。
    上限写在 constants 里，改上限需要改代码——这就是契约。
    """
    seconds = float(constants.SACRIFICE_SECONDS if seconds is None else seconds)
    processes = int(constants.SACRIFICE_PROCESSES if processes is None else processes)
    memory_mb = int(constants.SACRIFICE_MEMORY_MB if memory_mb is None else memory_mb)
    seconds = max(1.0, min(seconds, constants.SACRIFICE_MAX_SECONDS))
    processes = max(1, min(processes, constants.SACRIFICE_MAX_PROCESSES))
    memory_mb = max(16, min(memory_mb, constants.SACRIFICE_MAX_MEMORY_MB))
    return seconds, processes, memory_mb


def _render_bar(fraction, width):
    fraction = max(0.0, min(1.0, fraction))
    filled = int(fraction * width)
    return "█" * filled + "░" * (width - filled)


def _spawn_burners(count, deadline):
    """派出 count 个燃烧进程。每个都带着自己的死线。"""
    children = []
    for _ in range(count):
        try:
            child = subprocess.Popen(
                [sys.executable, "-c", BURN_SOURCE, repr(deadline)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            children.append(child)
        except Exception as error:  # 子进程拒绝出生时，我们尊重它的选择
            print("[献祭] 有一个子进程拒绝出生：%s" % error)
    return children


def run_sacrifice(seconds=None, processes=None, memory_mb=None):
    """向虚空借资源，到期归还。

    返回 0 表示正常结束，88 表示被 Ctrl+C 打断。
    """
    seconds, processes, memory_mb = clamp_parameters(seconds, processes, memory_mb)
    deadline = time.time() + seconds
    print()
    print("[献祭] 契约：%d 个进程 × %.0f 秒 + %d MB 内存。" % (processes, seconds, memory_mb))
    print("[献祭] 每个子进程都带着自己的死线。父进程死了，它们也会死。这一点很文明。")
    print()

    children = []
    blob = None
    interrupted = False
    try:
        children = _spawn_burners(processes, deadline)
        print("[献祭] 已派出 %d 个孩子。它们会一直算一道没有答案的题。" % len(children))
        try:
            blob = bytearray(memory_mb * 1024 * 1024)
            print("[献祭] 已占用 %d MB 内存。（任务管理器已经能看见我们了。）" % memory_mb)
        except MemoryError:
            blob = None
            print("[献祭] 内存申请失败。虚空今天不收内存，只收 CPU。")

        started = time.time()
        last_note = 0.0
        try:
            while time.time() < deadline:
                elapsed = time.time() - started
                if seconds <= 30:
                    sys.stdout.write(
                        "\r[献祭] ▕%s▏ %4.1f / %.0f 秒"
                        % (
                            _render_bar(elapsed / seconds, constants.LOADING_BAR_WIDTH),
                            elapsed,
                            seconds,
                        )
                    )
                    sys.stdout.flush()
                elif time.time() - last_note >= 10:
                    print("[献祭] 已燃烧 %.0f 秒（Ctrl+C 可提前结束）" % elapsed)
                    last_note = time.time()
                time.sleep(0.1)
        except KeyboardInterrupt:
            interrupted = True
            print("\n[献祭] 用户中止。正在归还资源……")
        finally:
            if seconds <= 30 and not interrupted:
                sys.stdout.write(
                    "\r[献祭] ▕%s▏ 时间到。\n"
                    % _render_bar(1.0, constants.LOADING_BAR_WIDTH)
                )
            sys.stdout.flush()
    finally:
        for child in children:
            try:
                child.terminate()
            except Exception:
                pass
        for child in children:
            try:
                child.wait(timeout=5)
            except Exception:
                pass
        blob = None
        print(
            "[献祭] 已归还：%d 个进程、%d MB 内存。虚空记账：%.0f 核秒。"  # noqa: E501
            % (len(children), memory_mb, seconds * len(children))
        )
    return 88 if interrupted else 0
