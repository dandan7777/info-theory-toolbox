"""AI 第一次生成的原始版本（仅作为“AI 的输出”证据保留，不被任何模块导入）。

保持原样，缺陷见 docs/AI协作记录.md：
  1) decode 用“逐长度试探 + 字符串切片”，复杂度 O(n^2)，且遇到无匹配前缀时 while 不退出（死循环）；
  2) decode 不支持单符号情形（码字是空串 ""），直接卡死；
  3) heapq 只比较 weight，权重相同时建树顺序不确定，结果不可复现；
  4) encode 未校验符号是否在码表中，静默抛 KeyError 且无提示；
  5) count_freq_from_file 直接 open，没有异常处理，空文件会 ZeroDivisionError。
"""

import heapq


class Node:
    def __init__(self, symbol=None, weight=0, left=None, right=None):
        self.symbol = symbol
        self.weight = weight
        self.left = left
        self.right = right

    def __lt__(self, other):
        return self.weight < other.weight


def build_code(freq_dict):
    heap = []
    for sym, w in freq_dict.items():
        heapq.heappush(heap, Node(symbol=sym, weight=w))

    while len(heap) > 1:
        n1 = heapq.heappop(heap)
        n2 = heapq.heappop(heap)
        heapq.heappush(heap, Node(weight=n1.weight + n2.weight, left=n1, right=n2))

    root = heap[0]
    code_table = {}

    def walk(node, cur):
        if node.symbol is not None:
            code_table[node.symbol] = cur
            return
        walk(node.left, cur + "0")
        walk(node.right, cur + "1")

    walk(root, "")
    return code_table


def encode(text, code_table):
    bits = ""
    for ch in text:
        bits += code_table[ch]
    return bits


def decode(bitstring, code_table):
    reverse_table = {v: k for k, v in code_table.items()}
    result = ""
    while bitstring:
        for l in range(1, len(bitstring) + 1):
            seg = bitstring[:l]
            if seg in reverse_table:
                result += reverse_table[seg]
                bitstring = bitstring[l:]
                break
    return result


def count_freq_from_file(path):
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    counts = {}
    for ch in content:
        counts[ch] = counts.get(ch, 0) + 1
    total = sum(counts.values())
    return {k: v / total for k, v in counts.items()}
