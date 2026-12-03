# -*- coding: utf-8 -*-
"""factory_factory.py — 工厂的工厂。

用户问的是“问题”，程序要经过五层工厂才能拿到一个能回答问题的对象：

    OracleFactoryFactory
        -> OracleFactory
            -> OracleFactory（它自己）
                -> OracleV3

如果你数过，会发现这几层里只有一层是有用的。
哪一层？我们也不知道——每改一次代码，答案就变一次。
"""

from .abstract_factory import AbstractOracleFactory, AbstractOracleFactoryFactory
from .oracle_v3 import OracleV3


class OracleFactory(AbstractOracleFactory):
    """具体工厂。

    它只生产一种产品，但接口上写了三种 engine_type。
    多出来的两种会走进 print 里的那句“尽管”。
    """

    def name(self):
        return "oracle-factory"

    def create_oracle(self, engine_type="v3"):
        print("[工厂] OracleFactory 决定生产 OracleV3（尽管你请求的是 %s）" % engine_type)
        return OracleV3()

    def create_factory(self):
        """生产一个工厂。

        返回 self。理由：“工厂也可以生产自己。”
        这句话在 2020 年的架构评审上通过了，评审人今天已经是公司 CTO。
        """
        print("[工厂] OracleFactory 生产了一个工厂：又是它自己")
        return self


class OracleFactoryFactory(AbstractOracleFactoryFactory):
    """工厂的工厂。它生产工厂，不生产产品。"""

    def name(self):
        return "oracle-factory-factory"

    def _do_init(self):
        print("[工厂] OracleFactoryFactory 开始初始化")

    def create_factory(self):
        print("[工厂] OracleFactoryFactory 生产了一个 OracleFactory")
        return OracleFactory()
