# -*- coding: utf-8 -*-
"""base_oracle.py — 基类。

v0 的实现。它作为一个基类活到了今天，
就像一个退休的人搬进了儿子家的客房。
"""

from .abstract_factory import AbstractOracle


class BaseOracle(AbstractOracle):
    """基类神谕。

    它不直接回答任何问题，但它定义了所有神谕回答问题的姿势。
    """

    def __init__(self):
        super().__init__()
        self._converged = False
        self._question = ""
        self._rounds = 0

    def name(self):
        return "base-nebula-9"

    def _do_init(self):
        """基类初始化。什么都不做，但做得很有仪式感。"""

    def run_convergence(self, question, rounds=88, callback=None):
        """收束宇宙。

        rounds 参数在这里只是被记下来，并没有真的循环 rounds 次。
        v3 会覆盖这个方法，并真的循环。
        这就是所谓的“向后兼容”：基类装睡，子类干活。
        """
        self._converged = False
        self._question = question or "沉默"
        self._rounds = rounds
        self._converge(question, rounds, callback)
        self._converged = True
        return self

    def predict(self, question, seed=None, verbose=False):
        if not self._converged:
            raise RuntimeError("必须先收束再预测。宇宙不喜欢跳步骤。")
        return "（基类不知道该说什么。）"

    def _converge(self, question, rounds, callback):
        raise NotImplementedError("v0 应该已经死了，但它还活着。")

    def _predict(self, question, seed=None, verbose=False):
        raise NotImplementedError("v0 应该已经死了，但它还活着。")
