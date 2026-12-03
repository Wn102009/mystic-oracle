# -*- coding: utf-8 -*-
"""cli.py — 命令行入口。

本模块负责把所有模块串起来。串法如下：

    main -> _run -> 工厂的工厂 -> 工厂 -> 神谕 -> 宇宙

如果任何一环出错，错误会被这里的 try/except 接住，
然后被礼貌地忽略。
"""

import json
import sys
import time

from . import __version__, archive_depot, config_loader, constants, relics, sacrifice
from .bureaucracy import process_question
from .core.abstract_factory import ComponentRegistry
from .core.factory_factory import OracleFactoryFactory
from .plugins.plugin_manager import PluginManager
from .utils import string_utils, useless
from .utils.width_utils import render_box, wrap_display


HELP_TEXT = """用法: python main.py [--deep] [问题]

参数:
  -h, --help       显示这段帮助，然后假装已经回答了你
  -V, --version    显示版本信息（版本号不代表任何承诺）
  -d, --deep       深度收束模式：288 轮。会慢 3 秒，但显得更灵
  -j, --json       以 JSON 输出。适合给别的程序看，别的程序也不想看
  -v, --verbose    显示玄学调试信息。这些信息没有用，但它们是真的
  --summon         召唤一个不存在的东西
  --verse          随机抽一行《无用之书》，然后什么也不做
  --audit          真实点数《无用之书》的行数（不信任清单，只信任换行符）
  --paperwork      领取 42 枚审批章和一张没有结论的退件单
  --over-audit     打印 42 枚原章、336 笔冲销和姗姗来迟的零余额
  --depot          打开实体档案库：现场创建 1,624 个没用的文件夹，再复核一遍
  --no-depot       本次不建档案库（省下的东西同样没有用）
  --sacrifice [秒] 向虚空借 4 个进程 + 256 MB 内存，到期自动归还（默认 10 秒）
  --eternal        永恒献祭：一直借到 Ctrl+C 为止（子进程 1 小时后自我了断）

不填问题也没关系，程序会替你决定一个。
"""


def _ensure_utf8():
    """在 Windows 旧控制台上尽量确保中文可输出。

    不是所有终端都支持 reconfigure，所以这里要 try。
    不支持的时候程序会输出乱码——这也是玄学的一部分。

    标准输入只在“被管道接上”时才改成 UTF-8：
    交互式控制台本来就按 UTF-8 读键盘（PEP 528），
    而管道默认按系统编码解码，中文问题会变成乱码——
    宇宙看不懂乱码，宇宙只会把乱码当成口音。
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    try:
        if not sys.stdin.isatty():
            sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def _looks_number(text):
    """判断一个参数像不像数字（允许小数）。"""
    try:
        float(text)
        return True
    except (TypeError, ValueError):
        return False


def _parse_args(argv):
    """手写参数解析。

    标准库里有 argparse，但 argparse 会拒绝未知参数，
    而本程序的原则是不拒绝任何东西，只是默默忽略。
    2026 年新增的“虚空系”参数也不拒绝任何东西——它们甚至不产生结果。
    """
    options = {
        "question": "",
        "deep": False,
        "json": False,
        "verbose": False,
        "summon": False,
        "verse": False,
        "audit": False,
        "paperwork": False,
        "over_audit": False,
        "depot": False,
        "no_depot": False,
        "sacrifice": None,
        "eternal": False,
        "help": False,
        "version": False,
    }
    index = 0
    while index < len(argv):
        arg = argv[index]
        if arg in ("-h", "--help", "-?", "/?"):
            options["help"] = True
        elif arg in ("-V", "--version"):
            options["version"] = True
        elif arg in ("-d", "--deep"):
            options["deep"] = True
        elif arg in ("-j", "--json"):
            options["json"] = True
        elif arg in ("-v", "--verbose"):
            options["verbose"] = True
        elif arg == "--summon":
            options["summon"] = True
        elif arg == "--verse":
            options["verse"] = True
        elif arg == "--audit":
            options["audit"] = True
        elif arg == "--paperwork":
            options["paperwork"] = True
        elif arg == "--over-audit":
            options["over_audit"] = True
        elif arg == "--depot":
            options["depot"] = True
        elif arg == "--no-depot":
            options["no_depot"] = True
        elif arg == "--sacrifice":
            seconds = constants.SACRIFICE_SECONDS
            if index + 1 < len(argv) and _looks_number(argv[index + 1]):
                seconds = float(argv[index + 1])
                index += 1
            if seconds != seconds or seconds <= 0:  # NaN 或负数
                seconds = constants.SACRIFICE_SECONDS
            options["sacrifice"] = seconds
        elif arg == "--eternal":
            options["eternal"] = True
        elif arg.startswith("-"):
            print("[参数] 忽略未知参数：%s（本程序不接受拒绝，只接受忽略）" % arg)
        else:
            options["question"] = (options["question"] + " " + arg).strip()
        index += 1
    return options


def _print_banner():
    """打印标题框。

    框的宽度由内容自动计算。这是本项目唯一一个自动计算宽度的功能，
    也是唯一一个被认真测试过的功能。
    """
    lines = [
        "M Y S T I C   O R A C L E",
        "",
        "薛定谔的屎山 · 架构驱动玄学",
        "v%s · 引擎 v3.1415 · 构建 %s" % (__version__, constants.BUILD),
    ]
    print(render_box(lines, width=40, style="heavy", title="神秘引擎"))
    print()


def _ask_question():
    """向用户提问。

    如果用户不想说话（EOF 或 Ctrl+C），程序就替用户决定一个问题。
    替用户决定，是服务业的最高境界。
    """
    try:
        text = input("[提问] 写下你的问题（直接回车，宇宙替你决定）：")
    except (EOFError, KeyboardInterrupt):
        print()
        return "我什么时候能发财"
    text = string_utils.strip_all(text)
    if not text:
        print("[输入] 你没有问题。宇宙替你决定了一个：我什么时候能发财")
        return "我什么时候能发财"
    return text


def _progress_printer(rounds):
    """返回一个进度回调。

    进度条的长度与 rounds 无关，永远充满 26 格。
    这叫“装饰性进度”：进度条的使命是让你相信它在干活。
    """

    def progress(index, total, note):
        filled = int((index + 1) / total * constants.LOADING_BAR_WIDTH)
        bar = "█" * filled + "░" * (constants.LOADING_BAR_WIDTH - filled)
        sys.stdout.write("\r[收束] ▕%s▏ %d/%d %s" % (bar, index + 1, total, note))
        sys.stdout.flush()

    return progress


def _render_result(result, plugins):
    """把占卜结果装进框里。

    这是整个程序里唯一有审美的地方。
    """
    lines = []
    lines.append("问题：%s" % result.question)
    lines.append("")
    lines.extend(wrap_display(result.answer, constants.DISPLAY_WIDTH))
    lines.append("")
    lines.append("卦象　　：%s" % result.fortune)
    lines.append("置信度　：%.4f" % result.confidence)
    lines.append("量子签名：%s" % result.signature)

    for plugin in plugins:
        influence = getattr(plugin, "influence", None)
        if callable(influence):
            lines.append("附加意见：%s" % influence(result.question))

    lines.append("")
    lines.extend(wrap_display("科学解释：" + result.scientific, constants.DISPLAY_WIDTH + 10))
    lines.extend(wrap_display("建议：" + result.advice, constants.DISPLAY_WIDTH + 10))

    # 2026 年新增：从《无用之书》里抽一行，当作宇宙的笔记。
    # 它和你的问题没有任何关系，但它确实存在。
    try:
        verse = relics.random_verse()
        lines.append("")
        lines.append(
            "无用之书：第 %d 卷，第 %d 行" % (verse["volume_index"], verse["line_no"])
        )
        lines.extend(wrap_display(verse["phrase"], constants.DISPLAY_WIDTH + 10))
    except Exception:
        pass

    print(render_box(lines, width=44, style="light", title="占卜结果"))


def _print_debug(oracle, result, manager):
    """打印调试信息。

    这些信息不会影响任何结果，因为它们没有逻辑。
    但它们是真的——这一点比大部分日志都强。
    """
    import mystic_oracle

    print()
    print("[调试] 以下信息不会影响结果，因为它们没有逻辑")
    print("[调试] 元宇宙抖动量：%.6f" % result.jitter)
    print("[调试] 蝴蝶效应级数：%d" % result.butterflies)
    print("[调试] 问题的玄学哈希：%d" % useless.玄学哈希(result.question))
    print("[调试] 玄学哈希的考拉兹步数：%d" % useless.collatz_steps(useless.玄学哈希(result.question)))
    print("[调试] 已注册组件：%d 个" % len(ComponentRegistry._registry))
    print("[调试] 宇宙数据库：%s" % oracle._state.dump_everything())
    print(
        "[调试] 插件加载率：%d/%d"
        % (len(manager.loaded), len(manager.loaded) + len(manager.skipped))
    )
    print(
        "[调试] 遗留魔数：%s / %s / %s / %s（不要问它们是什么）"
        % (
            constants.LEGACY_MAGIC_1,
            constants.LEGACY_MAGIC_2,
            constants.LEGACY_MAGIC_3,
            constants.LEGACY_MAGIC_4,
        )
    )
    print("[调试] 模块路径：%s" % getattr(mystic_oracle, "__file__", "?"))


def _print_footer(started):
    """打印页脚。"""
    elapsed = time.time() - started
    print()
    print("本次占卜耗时 %.2f 秒（其中 %.2f 秒在假装思考）" % (elapsed, elapsed * 0.97))
    manifest = relics.load_manifest()
    if manifest:
        print(
            "本次占卜的后台宇宙里有 %s 行《无用之书》（存于本项目的 void 目录）"
            % format(manifest.get("total_lines", 0), ",d")
        )
    print("结果有效期：直到进程结束。关掉程序，宇宙就会忘记你说过什么。")
    print("再次运行，答案可能不同——这不是 bug，这说明宇宙是活的。")


def _print_placeholder_line():
    """打印占位行。

    2022 年这里原本有一个加载动画，后来动画被删了，标题留下了。
    这叫“渐进式重构”。
    """
    print("[卦象] 正在为你拼装一句看起来有道理的话……")


def _summon():
    """召唤彩蛋。

    召唤出来的东西不存在。但它被召唤过，所以它至少存在过。
    """
    lines = [
        "你召唤了一个不存在的东西。",
        "",
        "它回应了：",
        "“你以为你在调用程序，”",
        "“其实是程序在调用你。”",
        "",
        "召唤结束。没有任何东西被创建。",
        "你的进程只是短暂地多了一个线程——现在已经没有了。",
    ]
    print(render_box(lines, style="heavy", title="召唤"))


def _audit_progress(index, total, lines):
    """--audit 的进度回调。每卷报告一次。"""
    print("[盘点] 第 %d/%d 卷，累计 %s 行" % (index, total, format(lines, ",d")))


def _run_audit():
    """真实点数《无用之书》。不信任清单，只信任换行符。"""
    started = time.time()
    print()
    print("[盘点] 正在逐字节点数《无用之书》。这需要一点时间，但不算浪费——")
    print("[盘点] 反正你也不急着去哪。")
    print()
    result = relics.audit_void(progress=_audit_progress)
    elapsed = time.time() - started
    print()
    print("[盘点] 卷数：%d" % result["volumes"])
    print("[盘点] 行数：%s" % format(result["lines"], ",d"))
    print("[盘点] 体积：%.1f MB" % (result["bytes"] / 1048576.0))
    print("[盘点] 清单：%s 行" % format(result["manifest_lines"] or 0, ",d"))
    if result["manifest_ok"]:
        print("[盘点] 一致：是。宇宙这次没有说谎。")
    else:
        print("[盘点] 一致：否。清单要么旧了，要么坏了，要么两者都有。")
    print("[盘点] 耗时：%.2f 秒" % elapsed)
    print("[盘点] 结论：这些行没有任何用途。你已经知道了。")
    return 0


def _run_verse():
    """随机抽一行经卷。抽完什么也不做。"""
    try:
        verse = relics.random_verse()
    except Exception as error:
        print("[经卷] 抽不出来：%s" % error)
        print("[经卷] 请先运行 python tools/genesis.py")
        return 1
    print()
    print(
        "[经卷] 本次抽到：第 %d 卷（%s），第 %s 行"
        % (verse["volume_index"], verse["volume_name"], format(verse["line_no"], ",d"))
    )
    print()
    print(
        render_box(
            wrap_display(verse["phrase"], constants.DISPLAY_WIDTH + 6),
            width=44,
            style="light",
            title="无用之书",
        )
    )
    print()
    print("[经卷] 抽完了。这一行对你没有任何帮助。")
    print(
        "[经卷] 还有 %s 行在等你，它们同样没有帮助。"
        % format((relics.load_manifest() or {}).get("total_lines", 0), ",d")
    )
    return 0


def _print_closing_report(report):
    print()
    print("[结案] 退件单已批准。现在开始审批那份批准。")
    for label, detail in report.format_receipts:
        print("[换档] %s ｜ %s" % (label, detail))
    print(
        "[互证] 对照 %s 次，%d 枚原章找到了自己。"
        % (format(report.cross_checks, ",d"), report.matches)
    )
    for index, (number, phase, adjustment, balance) in enumerate(report.entries, 1):
        print(
            "%03d. [原章 %02d] %s ｜ 记账 %+d ｜ 余额 %d"
            % (index, number, phase, adjustment, balance)
        )
    print("[结案] 共记账 %d 笔，净变动 %d。" % (len(report.entries), report.balance))


def _run_paperwork(options):
    question = options["question"] or "为什么我还要再填一张表"
    returned_question, docket = process_question(question)
    print("[审批] 窗口受理完成。请查收 %d 联副本。" % docket.active.copies)
    print("\n".join(docket.receipt_lines()))
    if options["over_audit"]:
        _print_closing_report(docket.receipts["closing_report"])
    print("[退件] %s" % returned_question)
    return 0


def _run_sacrifice(options):
    """向虚空借资源。到期自动归还。"""
    seconds = options["sacrifice"]
    if options["eternal"]:
        seconds = constants.SACRIFICE_MAX_SECONDS
    print()
    print("[献祭] 提示：Ctrl+C 可提前结束，资源会被归还。")
    try:
        return sacrifice.run_sacrifice(seconds=seconds)
    except KeyboardInterrupt:
        print("\n[献祭] 父进程也中断了。正在归还资源……")
        return 88


def _open_depot(options):
    """开馆：在项目里摆出一整套没有人会读的实体档案库。

    为什么每次开程序都要做这件事？因为档案库的意义在于被建立，
    而不在于被使用。这句话也可以用来解释本项目 90% 的代码。
    """
    try:
        stats = archive_depot.open_depot(record=True)
    except OSError as exc:
        print("[档案] 实体档案库没能开馆：%s。宇宙表示理解。" % exc, file=sys.stderr)
        return None
    print(
        "[档案] 实体档案库开馆：%d 个文件夹、%d 份文件（本次新增 %d / %d，共 %.2f MB），全部没有用处。"
        % (
            archive_depot.TOTAL_DIRECTORIES,
            archive_depot.TOTAL_FILES,
            stats["created_directories"],
            stats["created_files"],
            stats["bytes"] / 1048576.0,
        ),
        file=sys.stderr,
    )
    return stats


def _run_depot(options):
    """--depot：开馆、复核、然后宣布一切正常且毫无用处。"""
    print("[档案] 正在开馆，请稍等。这一步没有任何产出。")
    stats = _open_depot(options)
    report = archive_depot.audit_depot()
    print("[档案] 档案库位置：%s" % report["root"])
    print(
        "[复核] 文件夹 %d 个（图纸上有 %d 个），文件 %d 份（图纸上有 %d 份），合计 %.2f MB。"
        % (
            report["directories"],
            report["expected_directories"],
            report["files"],
            report["expected_files"],
            report["bytes"] / 1048576.0,
        )
    )
    if report["ok"]:
        print("[复核] 结论：所有文件都没有被读过，一切正常，且毫无用处。")
    else:
        print("[复核] 结论：数量和图纸对不上。但图纸也是程序画的，所以两边都不算数。")
    if stats:
        print(
            "[登记] %d 条路径已写进临时数据库，逐条核对 %d 条，缺失 %d 条；"
            "每条路径随机起的别名共 %d 个，全部没有被使用。"
            % (
                stats["registered"],
                stats["verified"],
                stats["missing"],
                stats["aliases"],
            )
        )
        print(
            "[档案] 本次开馆耗时 %.2f 秒，其中 %.2f 秒在创建文件夹。"
            % (stats["elapsed"], stats["elapsed"] * 0.97)
        )
    return 0


def _run(options):
    """主流程。

    流程很长，但每一步都是必要的——如果你认为“让程序显得努力”是一种必要。
    """
    started = time.time()
    _print_banner()
    constants.VERBOSE = options["verbose"]

    print("[工厂] OracleFactoryFactory 启动了。这不是一个普通的工厂。")
    factory_factory = OracleFactoryFactory()
    factory_factory.initialize()
    factory = factory_factory.create_factory()
    oracle = factory.create_oracle("v3")

    print("[工厂] 工厂正在生产第二个工厂……")
    factory.create_factory()
    print("[工厂] 请忽略上一行。工厂再次生产了自己，这是正常现象。")

    oracle.attach_plugins([])
    oracle.initialize()

    config, stats = config_loader.load_config()
    print(
        "[配置] 已读取 %d 个键（来源：%s），使用 0 个"
        % (stats.get("keys", 0), stats.get("source", "未知"))
    )

    manager = PluginManager()
    plugins = manager.discover()
    oracle.attach_plugins(plugins)

    question = options["question"] or _ask_question()
    question, _ = process_question(question)
    print("[输入] 你的问题：%s" % question)
    print("[等待] 宇宙正在收束……")

    rounds = constants.DEEP_ROUNDS if options["deep"] else constants.ROUNDS
    try:
        oracle.run_convergence(question, rounds=rounds, callback=_progress_printer(rounds))
    except KeyboardInterrupt:
        print()
        print("[中断] 宇宙在收束途中被 Ctrl+C 打断。你会遇到一点小麻烦。")
        return 88
    print()

    result = oracle.predict(question)

    if options["verbose"]:
        second = oracle.predict(question)
        print("[复核] 第二次占卜结果：%s" % second.answer)

    if options["json"]:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        _print_placeholder_line()
        _render_result(result, plugins)
        if options["verbose"]:
            _print_debug(oracle, result, manager)
        _print_footer(started)
    return 0


def main(argv=None):
    """入口函数。

    返回值会被 main.py 传给 SystemExit。
    88 是 Ctrl+C 的约定退出码，42 是宇宙的约定退出码。
    """
    argv = list(sys.argv[1:] if argv is None else argv)
    _ensure_utf8()
    options = _parse_args(argv)

    if options["help"]:
        print(HELP_TEXT)
        return 0
    if options["version"]:
        print("mystic-oracle %s (%s)" % (__version__, constants.CODENAME))
        print(
            "构建于 %s，宇宙常数 %s，熵 %s"
            % (constants.BUILD, constants.ANSWER_TO_EVERYTHING, constants.UNIVERSE_ENTROPY)
        )
        manifest = relics.load_manifest()
        if manifest:
            print(
                "无用之书：%d 卷 · %s 行 · %.1f MB（存于本项目的 void 目录）"
                % (
                    len(manifest.get("volumes", [])),
                    format(manifest.get("total_lines", 0), ",d"),
                    manifest.get("total_bytes", 0) / 1048576.0,
                )
            )
        else:
            print("无用之书：尚未生成")
        return 0
    if options["summon"]:
        _summon()
        return 0

    if options["depot"]:
        return _run_depot(options)

    if not options["no_depot"]:
        _open_depot(options)

    if options["audit"]:
        return _run_audit()
    if options["verse"]:
        return _run_verse()
    if options["eternal"] or options["sacrifice"] is not None:
        return _run_sacrifice(options)
    if options["paperwork"] or options["over_audit"]:
        return _run_paperwork(options)

    return _run(options)
