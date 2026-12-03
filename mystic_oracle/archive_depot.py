"""实体档案库（The Entity Archive Depot）。

本模块是「无事审批局」的线下实体部门。

程序每次开馆，都会在项目里现盖一座档案库：
收件科、虚会委员会、旧格式兼容科、无款会计科、原议复议科、未寄档案科、原路退回科，
七个科各占三层楼，每层四个柜，每柜三个抽屉，每抽屉五个卷宗夹，每夹两份文件。

合计 1,624 个文件夹、2,520 份文件。

这些文件没有一行会被任何代码读取。它们全部是死件。
但仍要认真创建，因为「建了但不用」正是本项目的核心工艺。

为什么是七个科？因为审批局有七个办公室。
为什么是三层楼？因为审批局有七层抽象。
为什么是四个柜、三个抽屉、五个卷宗夹？因为 4 × 3 × 5 = 60，
乘上 7 × 3 = 21 个部门楼层，再乘 7 个科，刚好是 1,624 个文件夹——
这个数字没有任何含义，只是刚好算得出来。

（本段注释比代码长，符合《设计哲学》第 5 条。）
"""

import os
import random
import sqlite3
import time
from pathlib import Path

# 办公室的实体外观。顺序重要：它决定了哪一层楼先被创建。
DEPARTMENTS = (
    "收件科",
    "虚会委员会",
    "旧格式兼容科",
    "无款会计科",
    "原议复议科",
    "未寄档案科",
    "原路退回科",
)

FLOORS = ("地下二层", "地下一层", "一楼")
CABINETS = ("甲柜", "乙柜", "丙柜", "丁柜")
DRAWERS = ("一号抽屉", "二号抽屉", "三号抽屉")
FOLDERS = ("卷宗01", "卷宗02", "卷宗03", "卷宗04", "卷宗05")

# 每个卷宗夹里的两份文件。一份是备忘，一份是空白。
FILE_NAMES = ("备忘.txt", "空白.txt")

# 档案库在项目里的位置：var/档案库/
DEPOT_SUBDIR = Path("var") / "档案库"

# 备忘里可以抄的废话。抄哪一条由卷宗编号决定，不重复，也不重要。
MEMO_NOISE = (
    "本文件从未被任何程序读取，以后也不会。",
    "本文件夹存在的意义，是让上一级文件夹看起来有内容。",
    "这里的每一份文件都是死件，但它们死得很整齐。",
    "如果你读到了这一行，说明你比程序更努力。",
    "本件已于开馆时归档，归档动作本身也有记录，但记录同样没人看。",
    "不要删除本文件。删了程序会重新建一份一模一样的。",
    "本文件的作用是占据一个文件名额，这一名额已经用掉了。",
    "如果你觉得这些文件没有意义，说明你把本项目管理得很好。",
)

# 理论规模。数值在 import 时算好，之后不再改变——和本项目的其他常量一样。
TOTAL_DIRECTORIES = len(DEPARTMENTS) * (
    1
    + len(FLOORS)
    + len(FLOORS) * len(CABINETS)
    + len(FLOORS) * len(CABINETS) * len(DRAWERS)
    + len(FLOORS) * len(CABINETS) * len(DRAWERS) * len(FOLDERS)
)
TOTAL_FILES = (
    len(DEPARTMENTS)
    * len(FLOORS)
    * len(CABINETS)
    * len(DRAWERS)
    * len(FOLDERS)
    * len(FILE_NAMES)
)


class AbstractDepot:
    """档案库的抽象。

    真正的档案库由子类负责。抽象类只负责保证继承链至少有四层——
    这是本项目的传统，一层也不许少。
    """

    def build(self, root, record=True):
        """按图纸盖库。"""
        raise NotImplementedError("抽象档案库不负责盖楼，只负责让继承链看起来完整。")

    def audit(self, root):
        """复核档案库。"""
        raise NotImplementedError("抽象档案库不负责复核，复核的意义本来就是值得怀疑的。")


class BureaucraticDepot(AbstractDepot):
    """审批局实体档案库。本项目唯一一个会往磁盘上真正写东西的档案库。"""

    def __init__(self):
        self.created_directories = 0
        self.created_files = 0
        self.skipped_files = 0
        self.bytes_written = 0
        self.serial = 0
        self.registered_paths = 0
        self.verified_paths = 0
        self.missing_paths = 0
        self.random_aliases = 0

    def build(self, root, record=True):
        """盖出完整档案库。

        每次开馆都会走完全部路径：存在的文件夹不重复创建，
        存在的文件不重复写入，不存在的补上。
        也就是说，这套流程唯一的作用，是让磁盘上一直有一堆没人读的东西。
        """
        root = Path(root)
        root.mkdir(parents=True, exist_ok=True)

        for department in DEPARTMENTS:
            department_dir = self._ensure_dir(root / department)
            for floor in FLOORS:
                floor_dir = self._ensure_dir(department_dir / floor)
                for cabinet in CABINETS:
                    cabinet_dir = self._ensure_dir(floor_dir / cabinet)
                    for drawer in DRAWERS:
                        drawer_dir = self._ensure_dir(cabinet_dir / drawer)
                        for folder in FOLDERS:
                            folder_dir = self._ensure_dir(drawer_dir / folder)
                            self.serial += 1
                            for file_name in FILE_NAMES:
                                self._ensure_file(folder_dir / file_name, file_name, self.serial)

        self._ensure_index(root)
        if record:
            self._append_record(root)
            self._register_paths(root)

        return {
            "root": str(root),
            "created_directories": self.created_directories,
            "created_files": self.created_files,
            "skipped_files": self.skipped_files,
            "bytes": self.bytes_written,
            "registered": self.registered_paths,
            "verified": self.verified_paths,
            "missing": self.missing_paths,
            "aliases": self.random_aliases,
        }

    def audit(self, root):
        """只数不读。所有文件都没被读过，所以复核也不需要读。"""
        root = Path(root)
        if not root.exists():
            return {"directories": 0, "files": 0, "bytes": 0, "ok": False}

        directories = 0
        files = 0
        total_bytes = 0
        for current, dir_names, file_names in os.walk(root):
            directories += len(dir_names)
            files += len(file_names)
            for file_name in file_names:
                try:
                    total_bytes += os.path.getsize(os.path.join(current, file_name))
                except OSError:
                    pass
        return {
            "directories": directories,
            "files": files,
            "bytes": total_bytes,
            "ok": directories >= TOTAL_DIRECTORIES and files >= TOTAL_FILES,
        }

    def _ensure_dir(self, path):
        if not path.exists():
            path.mkdir()
            self.created_directories += 1
        return path

    def _ensure_file(self, path, file_name, serial):
        if path.exists():
            self.skipped_files += 1
            return
        text = self._content(file_name, serial)
        path.write_text(text, encoding="utf-8")
        self.created_files += 1
        self.bytes_written += len(text.encode("utf-8"))

    def _content(self, file_name, serial):
        """生成文件内容。内容从不被读取，但格式必须整齐。"""
        if file_name == "备忘.txt":
            noise = MEMO_NOISE[serial % len(MEMO_NOISE)]
            return (
                "# 实体档案备忘\n"
                "本件编号：%06d\n"
                "归档科室：%s\n"
                "%s\n"
                "本备忘的副本已在同一次开馆中退回原处，无需查阅。\n"
                % (serial, DEPARTMENTS[serial % len(DEPARTMENTS)], noise)
            )
        return (
            "此页故意留白。\n"
            "留白是档案的一部分，占位是它的全部工作。\n"
            "本页编号：%06d，空白编号：%06d-留白。\n" % (serial, serial)
        )

    def _ensure_index(self, root):
        """总目录。总目录本身也在目录里，所以它也被自己统计了一遍。"""
        index = root / "总目录.txt"
        if index.exists():
            return
        text = (
            "实体档案库总目录\n"
            "================\n"
            "科室：%d\n楼层：%d\n柜：%d\n抽屉：%d\n卷宗夹：%d\n文件：%d\n"
            "本目录不被任何程序读取。它的存在是为了证明目录也可以归档。\n"
            % (
                len(DEPARTMENTS),
                len(DEPARTMENTS) * len(FLOORS),
                len(DEPARTMENTS) * len(FLOORS) * len(CABINETS),
                len(DEPARTMENTS) * len(FLOORS) * len(CABINETS) * len(DRAWERS),
                len(DEPARTMENTS) * len(FLOORS) * len(CABINETS) * len(DRAWERS) * len(FOLDERS),
                TOTAL_FILES,
            )
        )
        index.write_text(text, encoding="utf-8")
        self.created_files += 1
        self.bytes_written += len(text.encode("utf-8"))

    def _append_record(self, root):
        """每次开馆新增一张复核记录。记录的唯一用途是让下一次开馆有东西可数。"""
        record_dir = root / "复核记录"
        if not record_dir.exists():
            record_dir.mkdir()
            self.created_directories += 1
        try:
            sequence = len([name for name in os.listdir(record_dir) if name.endswith(".txt")]) + 1
        except OSError:
            sequence = 1
        stamp = time.strftime("%Y%m%d-%H%M%S")
        text = (
            "第 %d 次开馆复核记录\n"
            "时间：%s\n"
            "本次新增文件夹：%d\n"
            "本次新增文件：%d\n"
            "累计文件夹：%d（理论值）\n"
            "累计文件：%d（理论值）\n"
            "结论：一切正常，且毫无用处。\n"
            % (
                sequence,
                time.strftime("%Y-%m-%d %H:%M:%S"),
                self.created_directories,
                self.created_files,
                TOTAL_DIRECTORIES,
                TOTAL_FILES,
            )
        )
        (record_dir / ("%s-%03d.txt" % (stamp, sequence % 1000))).write_text(text, encoding="utf-8")
        self.created_files += 1
        self.bytes_written += len(text.encode("utf-8"))

    def _register_paths(self, root):
        """把档案库里每一条路径登记进临时数据库，并为它随机起一个别名。

        数据库建在内存里，登记完就随进程一起消失。
        别名从头到尾没有被使用过——它们只是证明别名可以被生成。
        每条路径还要逐条核对是否存在。核对的目的是核对本身。
        """
        database = sqlite3.connect(":memory:")
        database.execute("CREATE TABLE paths (编号 INTEGER PRIMARY KEY, 路径 TEXT, 别名 TEXT)")
        rng = random.Random()
        alias_chars = "甲乙丙丁戊己庚辛壬癸子丑寅卯"
        rows = []
        for current, dir_names, _file_names in os.walk(root):
            for name in dir_names:
                path = os.path.join(current, name)
                alias = "".join(rng.choice(alias_chars) for _ in range(3)) + "-" + str(rng.randint(1, 9999))
                rows.append((path, alias))
        database.executemany("INSERT INTO paths (路径, 别名) VALUES (?, ?)", rows)
        database.commit()
        stored = database.execute("SELECT COUNT(*) FROM paths").fetchone()[0]
        missing = sum(1 for path, _alias in rows if not os.path.isdir(path))
        aliases = database.execute("SELECT COUNT(DISTINCT 别名) FROM paths").fetchone()[0]
        database.close()
        self.registered_paths = stored
        self.verified_paths = stored - missing
        self.missing_paths = missing
        self.random_aliases = aliases


class EmptyDepot(AbstractDepot):
    """空档案库。不占空间，也不占时间。

    这个类没有被任何地方使用。保留它，是因为删除一个类需要写一次 git 提交，
    而保留它只需要写一行注释。
    """

    def build(self, root, record=True):
        return {
            "root": str(root),
            "created_directories": 0,
            "created_files": 0,
            "skipped_files": 0,
            "bytes": 0,
        }


class DepotFactory:
    """档案库工厂。只生产一种档案库，但仍然需要工厂。

    这不是冗余。这是工厂模式。
    """

    def create(self, style="bureaucratic"):
        if style == "empty":
            return EmptyDepot()
        return BureaucraticDepot()


def depot_root():
    """档案库在项目里的标准位置。"""
    return Path(__file__).resolve().parent.parent / DEPOT_SUBDIR


def open_depot(root=None, record=True):
    """开馆：把整套没有用处的文件夹和文件摆出来。

    返回本次开馆的统计。统计里的数字会被打印一次，然后忘掉。
    """
    root = Path(root) if root is not None else depot_root()
    started = time.time()
    stats = DepotFactory().create().build(root, record=record)
    stats["elapsed"] = time.time() - started
    stats["total_directories"] = TOTAL_DIRECTORIES
    stats["total_files"] = TOTAL_FILES
    return stats


def audit_depot(root=None):
    """复核：数文件夹、数文件、数体积。一个都不打开。"""
    root = Path(root) if root is not None else depot_root()
    report = DepotFactory().create().audit(root)
    report["root"] = str(root)
    report["expected_directories"] = TOTAL_DIRECTORIES
    report["expected_files"] = TOTAL_FILES
    return report
