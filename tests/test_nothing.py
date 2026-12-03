# -*- coding: utf-8 -*-
"""test_nothing.py — 测试。

本文件包含九个测试，全部通过，其中五个没有测试任何东西。
覆盖率工具报告 87%，因为覆盖率工具也被这几个测试骗了。

运行方式：
    python tests/test_nothing.py
    python -m unittest discover -s tests
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 测试也要说人话。Windows 的管道默认按系统编码输出，
# 不 reconfigure 的话，测试通过的喜讯会变成乱码。
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from mystic_oracle import constants, relics, sacrifice  # noqa: E402
from mystic_oracle.utils import useless  # noqa: E402


class TestNothing(unittest.TestCase):
    """测试“没有东西”这个假设。"""

    def test_true(self):
        """验证 True 是 True。"""
        self.assertTrue(True)

    def test_arithmetic(self):
        """验证 1 + 1 等于 2。

        如果这条测试失败了，说明数学坏了，不是代码坏了。
        """
        self.assertEqual(1 + 1, 2)

    def test_answer(self):
        """验证终极答案是 42。"""
        self.assertEqual(constants.ANSWER_TO_EVERYTHING, 42)

    def test_useless(self):
        """验证什么都不做的函数确实什么都不做。"""
        self.assertIsNone(useless.do_nothing("任何", 参数=True))

    def test_pass(self):
        """什么也不验证。

        这是全项目最诚实的测试。
        """
        pass


class TestVoid(unittest.TestCase):
    """测试《无用之书》与资源献祭的账本。

    这些测试不会真去数 300 万行——那件事交给 --audit，
    以及一个有耐心的人。
    """

    @unittest.skipUnless(relics.void_ready(), "《无用之书》尚未生成，跳过（先跑 python tools/genesis.py）")
    def test_manifest(self):
        """清单存在，并且承诺了 3,000,000 行。"""
        manifest = relics.load_manifest()
        self.assertIsNotNone(manifest, "《无用之书》尚未生成")
        self.assertEqual(manifest.get("total_lines"), constants.VOID_TOTAL_LINES)
        self.assertEqual(len(manifest.get("volumes", [])), constants.VOID_VOLUMES)

    @unittest.skipUnless(relics.void_ready(), "《无用之书》尚未生成，跳过（先跑 python tools/genesis.py）")
    def test_verse(self):
        """随机抽一行，抽到的句子必须非空。"""
        verse = relics.random_verse()
        self.assertIn("phrase", verse)
        self.assertTrue(verse["phrase"])
        self.assertGreater(verse["volume_index"], 0)

    def test_sacrifice_clamp(self):
        """献祭参数越界时必须被夹住，而不是照单全收。"""
        seconds, processes, memory_mb = sacrifice.clamp_parameters(999999, 999, 999999)
        self.assertEqual(seconds, constants.SACRIFICE_MAX_SECONDS)
        self.assertEqual(processes, constants.SACRIFICE_MAX_PROCESSES)
        self.assertEqual(memory_mb, constants.SACRIFICE_MAX_MEMORY_MB)
        seconds, processes, memory_mb = sacrifice.clamp_parameters(-1, 0, 1)
        self.assertGreaterEqual(seconds, 1.0)
        self.assertGreaterEqual(processes, 1)
        self.assertGreaterEqual(memory_mb, 16)


class TestDepot(unittest.TestCase):
    """测试实体档案库：它必须完整，且必须没有用。"""

    def test_depot(self):
        """盖一座库、复核一次、再开一次馆。"""
        from mystic_oracle import archive_depot

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "档案库"
            first = archive_depot.open_depot(root=root, record=False)
            self.assertEqual(first["created_directories"], archive_depot.TOTAL_DIRECTORIES)
            self.assertGreaterEqual(first["created_files"], archive_depot.TOTAL_FILES)
            self.assertGreater(first["bytes"], 0)

            report = archive_depot.audit_depot(root=root)
            self.assertTrue(report["ok"], "档案库和图纸对不上")
            self.assertEqual(report["directories"], archive_depot.TOTAL_DIRECTORIES)
            self.assertGreaterEqual(report["files"], archive_depot.TOTAL_FILES)

            second = archive_depot.open_depot(root=root, record=True)
            self.assertEqual(second["created_directories"], 1)
            self.assertEqual(second["created_files"], 1)
            self.assertGreaterEqual(second["registered"], archive_depot.TOTAL_DIRECTORIES)
            self.assertEqual(second["missing"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
