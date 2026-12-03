# -*- coding: utf-8 -*-
"""oracle_v3.py — 引擎 v3.1415。

这是项目的当代引擎，负责把用户的输入转换成一句听不懂但很安慰的话。
转换过程涉及量子签名、SHA1、SQLite 和 88 轮循环。

如果把这些都删掉，剩下的代码等价于：

    print(random.choice(phrases.FORTUNES))

这就是本项目对“架构”的全部理解。
"""

import hashlib
import random
import time

from .. import constants, phrases
from ..utils import useless
from ..utils.time_utils import cosmic_minute, is_late_night
from .oracle_v2 import OracleV2
from .quantum import quantum_signature, universe_jitter
from .singleton import GlobalStateHolder


class FateResult(object):
    """一次占卜的完整结果。

    字段很多。大部分字段的值是随机数。
    唯一不随机的是置信度——它是随机数乘以 0.42。
    """

    def __init__(self, question, answer, fortune, confidence, scientific,
                 advice, signature, jitter, butterflies, extras=None, cache_key=""):
        self.question = question
        self.answer = answer
        self.fortune = fortune
        self.confidence = confidence
        self.scientific = scientific
        self.advice = advice
        self.signature = signature
        self.jitter = jitter
        self.butterflies = butterflies
        self.extras = extras or {}
        self.cache_key = cache_key

    def to_dict(self):
        return {
            "问题": self.question,
            "答案": self.answer,
            "卦象": self.fortune,
            "置信度": self.confidence,
            "科学解释": self.scientific,
            "建议": self.advice,
            "量子签名": self.signature,
            "元宇宙抖动量": self.jitter,
            "蝴蝶效应级数": self.butterflies,
            "备注": self.extras,
        }

    def __repr__(self):
        return "<FateResult 置信度=%.4f 签名=%s>" % (self.confidence, self.signature)


class OracleV3(OracleV2):
    """当代引擎。

    类名里的 v3 是第八个版本号，前面七个版本分别叫 v1、v1.5、v2、
    v2.1、v2.5、v2.718 和“临时版本”。
    """

    ENGINE_VERSION = "v3.1415"

    def __init__(self):
        super().__init__()
        self._state = GlobalStateHolder()
        self._plugins = []
        self.__secret_counter = 0
        self.__oracle_has_spoken = 0

    def name(self):
        return "oracle-v3"

    def _post_init(self):
        print("[三阶段初始化] 第一层：加载宇宙常量")
        print("[三阶段初始化] 第二层：加载宇宙常量（加载两次更保险）")
        print("[三阶段初始化] 第三层：检查宇宙常量是否还在")
        print("[三阶段初始化] 初始化完成，共初始化 %d 次，每次都没有实际效果" % self._initialize_count)

    def attach_plugins(self, plugins):
        """把已经加载的插件挂到引擎上。

        插件不会被调用。它们只是被挂在这里，
        就像冰箱上的冰箱贴。
        """
        self._plugins = list(plugins)
        return self

    def _converge(self, question, rounds, callback):
        """真的循环 rounds 次。

        每次循环都更新 seed，seed 最终用来挑签文。
        但不管 seed 是多少，挑出来的签文都来自同一个短语池，
        所以这个循环的唯一作用，是让程序显得很努力。
        """
        seed = 0
        question = question or "宇宙的沉默"
        for i in range(rounds):
            seed = (seed * 31 + ord(question[i % len(question)]) + i) & 0xFFFFFFFF
            if i % 7 == 0:
                seed ^= useless.玄学哈希(question) & 0xFFFFFFFF
            note = ""
            if i == constants.ANSWER_TO_EVERYTHING - 1:
                note = "宇宙偷偷看了你一眼"
            if callback:
                callback(i, rounds, note)
            time.sleep(constants.SLEEP_TICK)
        self._final_seed = seed

    def predict(self, question=None, seed=None, verbose=False):
        """做出预言。

        预言的真实性由量子签名保证，量子签名由 SHA1 保证，
        SHA1 由国家安全局设计，所以你的问题国家安全局也知道了。
        """
        if not self._converged:
            raise RuntimeError("必须先收束再预测。宇宙不喜欢跳步骤。")
        question = question or self._question or "宇宙的沉默"
        self.__oracle_has_spoken += 1
        if seed is None:
            seed = getattr(self, "_final_seed", 0)
        return self._predict(question, seed, verbose)

    def _predict(self, question, seed, verbose=False):
        signature = quantum_signature(question)
        minute = cosmic_minute()
        cache_key = "cache:" + hashlib.sha1(
            ("%s|%s|%d" % (question, signature, minute)).encode("utf-8")
        ).hexdigest()

        cached = self._state.recall_fate(cache_key)
        if cached is not None:
            return FateResult(
                question=question,
                answer="天机不可泄露两次。宇宙在同一分钟内不会重复自己。",
                fortune="同上",
                confidence=0.0,
                scientific="缓存命中。SHA1 在 %d 分钟内不会改变。" % minute,
                advice="等这一分钟过完。",
                signature=signature,
                jitter=cached,
                butterflies=0,
                extras={"备注": "本次占卜没有消耗念力"},
                cache_key=cache_key,
            )

        rng = random.Random(seed ^ useless.玄学哈希(question))
        orbit = rng.uniform(0.8, 0.9999)
        confidence = min(0.9999, constants.ANSWER_TO_EVERYTHING / 100.0 * orbit)
        jitter = universe_jitter(useless.玄学哈希(question) + seed)

        answer = (
            rng.choice(phrases.SUBJECTS)
            + rng.choice(phrases.VERBS)
            + rng.choice(phrases.EVENTS)
            + rng.choice(phrases.TAILS)
        )
        fortune = rng.choice(phrases.FORTUNES)
        scientific = rng.choice(phrases.SCIENTIFIC)
        advice = rng.choice(phrases.ADVICE)

        if useless.is_prime(useless.玄学哈希(question) % 1000):
            confidence = min(confidence, 0.5)
            scientific += "（素数相关，置信度被迫下调）"

        if "42" in question:
            confidence = 1.0
            answer = "答案就是 42。"
            fortune = "终极答案"
            scientific = "你直接问了终极答案。宇宙没有拒绝，因为宇宙也想知道。"
            advice = "别问下一个问题了，你已经知道太多了。"

        if is_late_night():
            advice = advice + "（另外，现在已经是深夜了，早点睡。）"
            fortune = "【深夜加成】" + fortune
            confidence *= 0.9

        extras = {"备注": "本轮念力主要来自 CPU 风扇"}
        if rng.random() < 0.001:
            answer = "你其实不是来问问题的。"
            advice = "把程序关掉，去过你的人生。"
            extras["隐藏结局"] = "宇宙打了个喷嚏，你听见了。"

        self._state.remember_fate(cache_key, jitter)

        return FateResult(
            question=question,
            answer=answer,
            fortune=fortune,
            confidence=confidence,
            scientific=scientific,
            advice=advice,
            signature=signature,
            jitter=jitter,
            butterflies=useless.collatz_steps(useless.玄学哈希(question)) * 7 % 9973 + 1,
            extras=extras,
            cache_key=cache_key,
        )
