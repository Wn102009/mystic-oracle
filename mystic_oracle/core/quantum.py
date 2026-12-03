# -*- coding: utf-8 -*-
"""quantum.py — 量子签名。

量子签名的用途是给每一个问题生成一个“独一无二”的指纹。
实现方式是三条线程各算一次 MD5，然后取第一个。

因为 GIL 的存在，三条线程实际上是一条线程在排队。
项目文档把这种执行方式称为“量子串行”——观测即排队。
"""

import hashlib
import threading


def quantum_signature(question):
    """计算问题的量子签名。

    返回 8 位十六进制字符串。同样的输入永远得到同样的输出，
    所以它更接近公证，而不是量子。
    """
    digest = []
    lock = threading.Lock()

    def observe(index):
        value = hashlib.md5(("%d:%s" % (index, question)).encode("utf-8")).hexdigest()
        with lock:
            digest.append((index, value))

    workers = [threading.Thread(target=observe, args=(i,)) for i in range(3)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()

    digest.sort(key=lambda pair: pair[0])
    return digest[0][1][:8] if digest else "00000000"


def universe_jitter(seed):
    """宇宙抖动。

    返回 0 到 1 之间的浮点数，表示宇宙在回答时的轻微手抖。
    这个值会被打印出来，但不会被用来影响任何结果。
    """
    return (abs(int(seed)) % 9973) / 9973.0
