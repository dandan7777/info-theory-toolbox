"""选做：对真实文本统计字符频率，比较经验熵与哈夫曼平均码长。

用法：
    python scripts/entropy_demo.py data/sample.txt
"""

import os
import sys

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


def main(path: str) -> None:
    freq = count_freq_from_file(path)
    if not freq:
        print(f"{path} 是空文件")
        return
    table = build_code(freq)
    h = entropy(freq)
    l = average_code_length(freq, table)
    eta = efficiency(freq, table)

    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    print(f"文件：{path}")
    print(f"字符总数：{len(text)}    互异符号数：{len(freq)}")
    print(f"经验熵 H(X)      = {h:.4f} bit/符号")
    print(f"平均码长 L       = {l:.4f} bit/符号")
    print(f"编码效率 η = H/L = {eta * 100:.2f}%")
    print(f"冗余 L - H       = {l - h:.4f} bit/符号")
    # 自检：编码后总比特数应等于 Σ 出现次数 × 码长
    bits = encode(text, table)
    assert len(bits) == round(sum(freq[c] * len(table[c]) for c in freq) * len(text))
    assert decode(bits, table) == text
    print(f"压缩后比特数：{len(bits)}（原始按 8 bit/字符估算 {len(text) * 8} bit）")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/sample.txt")
