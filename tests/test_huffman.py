"""哈夫曼编码器的 pytest 测试。

判定原则：哈夫曼码不唯一（0/1 分配、同权合并顺序都会改码字），
因此测试只校验 码长、平均码长、编码效率 以及 编解码可逆、前缀码性质。
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from huffman.huffman import (  # noqa: E402
    average_code_length,
    build_code,
    count_freq_from_file,
    decode,
    efficiency,
    encode,
    entropy,
)

# 课件标准样例
KE_PROBS = {"s0": 0.4, "s1": 0.3, "s2": 0.15, "s3": 0.1, "s4": 0.05}


def test_课件样例_码长集合():
    table = build_code(KE_PROBS)
    lengths = sorted(len(v) for v in table.values())
    assert lengths == [1, 2, 3, 4, 4]


def test_课件样例_平均码长():
    table = build_code(KE_PROBS)
    assert average_code_length(KE_PROBS, table) == pytest.approx(2.05, abs=1e-9)


def test_课件样例_编码效率():
    table = build_code(KE_PROBS)
    assert entropy(KE_PROBS) == pytest.approx(2.0087, abs=1e-3)
    assert efficiency(KE_PROBS, table) == pytest.approx(0.98, abs=1e-3)


def test_平均码长不低于熵():
    for probs in ([0.4, 0.3, 0.15, 0.1, 0.05], [0.5, 0.5], [0.25] * 4, [0.9, 0.05, 0.05]):
        freq = {f"x{i}": p for i, p in enumerate(probs)}
        table = build_code(freq)
        assert average_code_length(freq, table) >= entropy(freq) - 1e-12


def test_编码后再解码可还原原文():
    # 码字按“字符”编码，故用单字符符号表示同一组概率
    freq = {"A": 0.4, "B": 0.3, "C": 0.15, "D": 0.1, "E": 0.05}
    table = build_code(freq)
    text = "ABACEDABB"
    bits = encode(text, table)
    assert decode(bits, table) == text


def test_中文文本编解码可逆():
    text = "信息论与编码课程实践"
    freq = {ch: text.count(ch) for ch in set(text)}
    table = build_code(freq)
    assert decode(encode(text, table), table) == text


def test_码表是前缀码():
    table = build_code(KE_PROBS)
    codes = list(table.values())
    for i, a in enumerate(codes):
        for j, b in enumerate(codes):
            if i != j:
                assert not b.startswith(a), f"{a!r} 是 {b!r} 的前缀"


def test_空输入():
    """空输入：编码得到空比特串，解码空串得到空串，不抛异常。

    理由：空文本没有符号需要表示，比特数和符号数都应为 0，
    这是编解码的“单位元”情形，任何抛错都会让批量处理文件时中断。
    """
    table = build_code(KE_PROBS)
    assert encode("", table) == ""
    assert decode("", table) == ""


def test_只有一种符号():
    """单符号输入：约定该符号码字长度 0，比特数 = 0；解码时按总长还原。

    理由：信源只有一个取值，信息量 H=0，不需要任何比特就能确定符号，
    这正是哈夫曼编码熵为零的极限情形；用长度 0 的码字最自洽。
    """
    table = build_code({"X": 5})
    assert table == {"X": ""}
    assert encode("XXXXX", table) == ""
    # 为了验证可逆性，这里人为给出 5 个占位比特，解码应还原 5 个 X
    assert decode("10101", table) == "XXXXX"


def test_未登录符号报错():
    table = build_code({"a": 0.5, "b": 0.5})
    with pytest.raises(KeyError):
        encode("abc", table)


def test_非法比特串报错():
    table = build_code({"a": 0.6, "b": 0.3, "c": 0.1})   # a=1, b=00, c=01
    bits = encode("abc", table)
    with pytest.raises(ValueError):
        decode("0", table)             # 只走到内部结点，码字被截断
    with pytest.raises(ValueError):
        decode("2" + bits, table)      # 含非 0/1 字符


def test_空频率报错():
    with pytest.raises(ValueError):
        build_code({})


def test_权重相同时结果可复现():
    freq = {"a": 0.2, "b": 0.2, "c": 0.2, "d": 0.2, "e": 0.2}
    assert build_code(freq) == build_code(freq)


def test_统计文件字符频率(tmp_path):
    p = tmp_path / "demo.txt"
    p.write_text("aababc", encoding="utf-8")
    freq = count_freq_from_file(str(p))
    assert freq["a"] == pytest.approx(3 / 6)
    assert freq["b"] == pytest.approx(2 / 6)
    assert freq["c"] == pytest.approx(1 / 6)
    assert sum(freq.values()) == pytest.approx(1.0)
