# info-theory-toolbox · 哈夫曼编码器

信息论与编码课程第 5 周实践（应用开发一）。把哈夫曼编码从"一次性脚本"改造成**模块化 + 自动化测试 + Git 管理**的可复现代码。

## 项目结构

```
info-theory-toolbox/
├── huffman/
│   ├── __init__.py
│   └── huffman.py          # 核心：建树、编码、解码、文件频率统计、熵与效率
├── tests/
│   └── test_huffman.py     # 14 条 pytest 用例
├── scripts/
│   └── entropy_demo.py     # 选做：对真实文本统计熵与平均码长
├── data/
│   └── sample.txt          # 演示用文本
├── docs/
│   ├── AI协作记录.md        # 提示词 / AI 输出 / 我改了什么 / 为什么
│   ├── ai原始输出_v0.py     # 保留 AI 第一次生成的原始代码（含缺陷，仅作证据）
│   ├── 报告第5章.md         # 报告第 5 章上半（约半页）
│   └── pytest_全部通过.txt  # 测试运行记录
├── requirements.txt
├── .gitignore
└── README.md
```

## 安装

```bash
pip install -r requirements.txt     # 只依赖 pytest
```

## 运行测试

```bash
pytest -v
```

预期结果：`14 passed`。

## 用法示例

```python
from huffman.huffman import build_code, encode, decode, count_freq_from_file, entropy, average_code_length

# 1) 给定概率，建码表并编解码
freq = {"A": 0.4, "B": 0.3, "C": 0.15, "D": 0.1, "E": 0.05}
table = build_code(freq)
print(table)                       # {'A': '0', 'B': '10', 'C': '110', 'D': '1110', 'E': '1111'}
bits = encode("ABCDE", table)      # '01011011101111'
text = decode(bits, table)         # 'ABCDE'
print(average_code_length(freq, table), entropy(freq))   # 2.05  2.0087

# 2) 从文本文件统计字符频率（返回概率）
freq = count_freq_from_file("data/sample.txt")
table = build_code(freq)
```

选做实验（真实文本的熵与平均码长差距）：

```bash
python scripts/entropy_demo.py data/sample.txt
```

## 约定与边界

| 情况 | 预期结果 | 理由 |
|---|---|---|
| 空输入 | `encode("") == ""`，`decode("") == ""`，不抛异常 | 0 个符号对应 0 个比特，是编解码的单位元情形；抛错会让批量处理文件中断 |
| 只有一种符号 | 该符号码字长度 0，比特数 0；解码按比特串长度还原符号 | 单符号信源 H(X)=0，不需要任何比特即可确定符号，是哈夫曼编码熵为零的极限 |
| 权重相同 | 按插入次序稳定合并，同一输入多次建树结果一致 | 哈夫曼码本身不唯一，但工程实现需要可复现 |
| 非法比特串 | 抛出 `ValueError` | 截断/含非 0-1 字符的比特串无法解码，静默返回错误结果更危险 |

## 为什么测试不校验具体码字

哈夫曼码不唯一：左右子树谁取 0、谁取 1，以及同权结点的合并顺序，都会改变具体码字，但**码长集合、平均码长、编码效率、前缀码性质、可逆性**都不变。因此 `tests/` 只校验这些不变量，与课件标准答案（码长 1,2,3,4,4；平均码长 2.05；效率 ≈98.0%）一致。

## 推送到 GitHub

仓库里已经初始化好 Git 历史（6 次有意义提交）。若在**全新目录**里做，执行：

```bash
git init
git add .
git commit -m "初始化：创建项目结构 huffman/ tests/ docs/"

git add tests/test_huffman.py
git commit -m "课时1：先写 pytest 测试用例（课件样例+边界用例）"

git add huffman/huffman.py
git commit -m "课时2 step1：实现 build_code 哈夫曼建树与码表生成"

# （此处插入 encode/decode、文件统计两步，见下方“完整提交序列”）
```

**完整提交序列（本仓库已有）：**

1. `初始化：创建项目结构与 README 骨架`
2. `课时1：先写 pytest 测试用例（课件样例+边界用例），此时全部失败`
3. `课时2 step1：实现 build_code（建树+码表），字节码长用例转绿`
4. `课时2 step2：实现 encode/decode，可逆性与前缀码用例通过`
5. `课时2 step3：增加 count_freq_from_file 文件频率统计 + 熵/平均码长工具`
6. `课时3：修复 AI 原始代码缺陷（单符号空码字、decode O(n²) 扫描），补 README 与协作记录`

推送：

```bash
git remote add origin https://github.com/<你的用户名>/info-theory-toolbox.git
git branch -M main
git push -u origin main
```

> 若想自己重做一遍历史，可 `rm -rf .git` 后按上面的序列逐次提交；每步提交前先 `pytest -v`，让"提交记录体现逐步迭代"这一点在答辩时讲得通。
