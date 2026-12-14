# 广义《明日方舟》的少人通关复杂度

**ChatGPT 与 qunller** · 独立研究预印本 · 2026-12-13

[English README](README.en.md) · **[English PDF](paper-en.pdf)** · [English TeX](paper-en.tex) · **[中文 PDF](paper.pdf)** · [研究摘要](paper.md) · [TeX 源码](paper.tex) · [Lean 说明](lean/README.md)

即使只有一名干员，操作时序和同时存活的敌人仍能编码 3-SAT。若再给并发敌人数一个常数上界，论文主模型可以逐帧动态规划求解。该区别针对可扩展的显式路径模型，不是原版客户端的复杂度鉴定。

## 从干净目录复现

Python 3.10+，仅使用标准库。推荐运行 `python verify_release.py`，它在临时目录中执行 13 项单元测试、重建并核对 9 个数据文件，还会核对 Lean 源码摘要。它不重新编译 Lean。

如需手工逐项运行，不要使用 -O。以下命令在项目根目录执行，实验脚本覆盖 experiments 下各自的结果。

~~~sh
python -m unittest -v
python check_cover.py
python check_examples.py
python run_experiments.py
python run_parallel.py
python small_stage.py
python run_fixed.py
~~~

| 研究内容 | 实现与结果 |
|---|---|
| 一人、六人模型 | [关卡与一人搜索](simulator/fixed.py)、[六人回放测试](test_fixed.py)、[510 个公式](experiments/fixed.csv)、[样例](experiments/fixed_examples.json) |
| 通用回放与时序 | [逐帧引擎](simulator/engine.py)、[转场临界点](experiments/small_stage.json) |
| 顶点覆盖 | [生成器](simulator/generator.py)、[仅限串行波次的搜索器](simulator/solver.py)、[比较表](experiments/results.csv) |
| 同步防线 | [生成和提取覆盖](simulator/parallel.py)、[实验记录](experiments/parallel.json) |

固定人数实验按公式族中子句顺序的位掩码枚举。录制命令用帧号作键，值为身份与高台，null 高台表示撤退。固定组的 0、1 分别表示左、右。胜负由独立引擎核对。反例数据中的 null 回放表示搜索无解。

安装含 ctex、Fandol、TikZ 的 TeX Live 后，在根目录分别对 paper.tex 和 paper-en.tex 运行两次 xelatex -halt-on-error，英文版使用 TeX Gyre Pagella。Lean 检查见 [说明](lean/README.md)。

## 研究记录

[计划表](研究计划与进度.md) · [文献核查](文献核查.md) · [基础定义](明日方舟复杂度-01-形式化定义.md) · [单次部署](明日方舟复杂度-03-顶点覆盖归约.md) · [有限费用](明日方舟复杂度-04-有限费用归约.md) · [动态实验](明日方舟复杂度-05-动态实验.md) · [自然回费](明日方舟复杂度-06-自然回费与少人通关.md) · [游戏对照](明日方舟复杂度-07-游戏机制对照.md)。

分周文档记录各阶段结论，第四周结果以论文为准。旧版资料单独归档，发布包不包含过时证明。原项目许可说明及 AI 署名见 [发布说明](PUBLICATION.md)。


