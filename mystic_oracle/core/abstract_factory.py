# -*- coding: utf-8 -*-
"""abstract_factory.py — 抽象工厂体系。

真正的抽象工厂模式有四种角色：抽象工厂、具体工厂、抽象产品、具体产品。
本项目实现了六种。多出来的两种是为了让架构图看起来对称。

本模块的类名全部以 Abstract 开头，因为 2020 年的一篇文章说
“好的架构应该一眼看出抽象层次”。现在一眼能看出来的只有绝望。
"""

from abc import ABCMeta, abstractmethod


class ComponentRegistry(ABCMeta):
    """组件注册表。

    任何继承抽象组件的类都会被自动登记到 _registry。
    这个功能从来没有被真正查询过，但它是本项目的灵魂。
    """

    _registry = {}

    def __new__(mcs, name, bases, namespace, **kwargs):
        cls = super().__new__(mcs, name, bases, namespace, **kwargs)
        if not name.startswith("Abstract"):
            ComponentRegistry._registry[name] = cls
        return cls


class AbstractOracleComponent(metaclass=ComponentRegistry):
    """所有组件的最终祖先。

    继承链上的每一层都会调用一次 initialize()，
    所以初始化过程总共有三层，而三层做的都是同一件事。
    """

    def __init__(self):
        super().__init__()
        self._initialized = False
        self._component_name = self.__class__.__name__
        self._initialize_count = 0

    @abstractmethod
    def name(self):
        """组件名字。子类必须实现，虽然大多数子类返回的就是类名。"""

    def initialize(self):
        """初始化。

        可以重复调用。重复调用会重新初始化。
        项目里没有任何地方重复调用过它，但接口保持了这个自由。
        """
        self._initialize_count += 1
        self._do_init()
        self._do_init_again()
        self._post_init()
        self._initialized = True

    def _do_init(self):
        """各层初始化的第一层。"""

    def _do_init_again(self):
        """各层初始化的第二层。

        和第一层完全一样，但名字更长。
        """

    def _post_init(self):
        """各层初始化的第三层。"""


class AbstractOracle(AbstractOracleComponent):
    """抽象神谕。

    注意：divine() 方法在 2021 年被删除了，
    当时的 code review 结论是“所有神谕都能占卜，不需要专门的方法”。
    这句话的意思是：删不删都一样。
    """

    @abstractmethod
    def run_convergence(self, question, rounds=88, callback=None):
        """收束宇宙。rounds 是轮数，callback 是进度回调。"""

    @abstractmethod
    def predict(self, question, seed=None, verbose=False):
        """做出预言。未收束的宇宙不应该被预言。"""


class AbstractOracleFactory(AbstractOracleComponent):
    """抽象工厂。

    它自己能生产工厂，因为工厂也是一种产品。
    """

    @abstractmethod
    def create_oracle(self, engine_type="v3"):
        """生产一个神谕。"""

    @abstractmethod
    def create_factory(self):
        """生产一个工厂。"""


class AbstractOracleFactoryFactory(AbstractOracleComponent):
    """抽象工厂的工厂。

    这个名字里有四个词，其中三个是“工厂”。
    英文名 AbstractOracleFactoryFactory 有 29 个字母，
    是全项目最长的标识符，也是本项目唯一的成就。
    """

    @abstractmethod
    def create_factory(self):
        """生产一个抽象工厂。"""
