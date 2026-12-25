"""哈夫曼（Huffman）编码核心模块。

对外接口：
    build_code(freq)          -> 码表 {符号: "01"串}
    encode(text, code_table)  -> 比特串
    decode(bits, code_table)  -> 原文
    count_freq_from_file(p)   -> 符号频率（归一化概率）
    entropy / average_code_length / efficiency  -> 理论指标
"""

from __future__ import annotations

import heapq
import math
from typing import Dict, Iterable, Mapping


class Node:
    """哈夫曼树结点。order 用于权重相同时的稳定排序。"""

    __slots__ = ("symbol", "weight", "left", "right", "order")

    def __init__(self, symbol=None, weight=0.0, left=None, right=None, order=0):
        self.symbol = symbol
        self.weight = weight
        self.left = left
        self.right = right
        self.order = order

    def __lt__(self, other: "Node") -> bool:
        # 权重不同比权重；权重相同比插入次序，保证建树结果可复现
        if self.weight != other.weight:
            return self.weight < other.weight
        return self.order < other.order


def build_code(freq: Mapping) -> Dict:
    """由符号频率（或概率）构造哈夫曼码表。

    freq: {符号: 权重}，权重须为正数。
    返回 {符号: 码字字符串}，满足前缀码性质。
    """
    if not freq:
        raise ValueError("freq 不能为空")
    if any(w <= 0 for w in freq.values()):
        raise ValueError("频率必须为正数，否则该符号不可能出现")

    heap = []
    for i, (sym, w) in enumerate(freq.items()):
        heapq.heappush(heap, Node(symbol=sym, weight=float(w), order=i))

    # 边界：只有 1 种符号，约定码字为空串（不需要任何比特即可确定该符号）
    if len(heap) == 1:
        return {heap[0].symbol: ""}

    order = len(freq)
    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        heapq.heappush(
            heap, Node(weight=a.weight + b.weight, left=a, right=b, order=order)
        )
        order += 1

    code_table: Dict = {}

    def walk(node: Node, prefix: str) -> None:
        if node.symbol is not None:      # 叶子
            code_table[node.symbol] = prefix
            return
        walk(node.left, prefix + "0")
        walk(node.right, prefix + "1")

    walk(heap[0], "")
    return code_table

def encode(text: str, code_table: Mapping) -> str:
    """按码表把文本编码为比特串（'0'/'1' 字符串）。"""
    if text == "":
        return ""
    out = []
    for ch in text:
        try:
            out.append(code_table[ch])
        except KeyError:
            raise KeyError(f"符号 {ch!r} 不在码表中") from None
    return "".join(out)


def _build_trie(code_table: Mapping) -> Dict:
    """把码表建成前缀树，供 decode 做 O(n) 解码。"""
    trie: Dict = {}
    for sym, code in code_table.items():
        node = trie
        for bit in code:
            node = node.setdefault(bit, {})
        if node:  # 该位置已有子结点 => 不是前缀码
            raise ValueError(f"码表不是前缀码：{sym!r} 的码字 {code!r} 是其他码字的前缀")
        node["#sym"] = sym
    return trie


def decode(bits: str, code_table: Mapping) -> str:
    """把比特串解码回原文；非法比特串抛出 ValueError。"""
    if not isinstance(bits, str) or set(bits) - {"0", "1"}:
        raise ValueError("比特串只能由 '0' 和 '1' 组成")
    if bits == "":
        return ""

    trie = _build_trie(code_table)
    # 单符号：码字为空串，比特串长度即为该符号重复次数
    if "" in code_table.values():
        if len(code_table) != 1:
            raise ValueError("空码字只允许出现在单符号情形")
        return next(iter(code_table)) * len(bits)

    out = []
    node = trie
    for bit in bits:
        node = node.get(bit)
        if node is None:
            raise ValueError("比特串不是合法的哈夫曼编码")
        sym = node.get("#sym")
        if sym is not None:
            out.append(sym)
            node = trie
    if node is not trie:            # 最后一段没有落在叶子上 => 截断
        raise ValueError("比特串在码字中途结束")
    return "".join(out)


def count_freq_from_file(path, encoding: str = "utf-8", normalize: bool = True) -> Dict:
    """读取文本文件并统计字符频率。

    normalize=True 时返回概率（各字符出现次数 / 总字符数），否则返回原始计数。
    """
    with open(path, "r", encoding=encoding) as f:
        content = f.read()
    counts: Dict = {}
    for ch in content:
        counts[ch] = counts.get(ch, 0) + 1
    if not counts:
        return {}
    if not normalize:
        return counts
    total = sum(counts.values())
    return {ch: c / total for ch, c in counts.items()}


# ---------------- 理论指标（测试与选做实验用） ----------------

def entropy(freq: Iterable) -> float:
    """信源熵 H(X)，单位 bit/符号。freq 为 {符号: 概率}。"""
    total = sum(freq.values())
    h = 0.0
    for w in freq.values():
        if w <= 0:
            continue
        p = w / total
        h -= p * math.log2(p)
    return h


def average_code_length(freq: Mapping, code_table: Mapping) -> float:
    """平均码长 L = Σ p_i * len(code_i)。"""
    total = sum(freq.values())
    return sum(w / total * len(code_table[s]) for s, w in freq.items())


def efficiency(freq: Mapping, code_table: Mapping) -> float:
    """编码效率 η = H(X) / L。"""
    l = average_code_length(freq, code_table)
    if l == 0:
        return 1.0
    return entropy(freq) / l
