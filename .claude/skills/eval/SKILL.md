---
name: eval
description: 为 R2/R3 需求设计评测：结果标准、硬规则、用例集、dev/holdout、通过阈值，并用 grade.py 打分。用户问"怎么验收""怎么判断做得好""通过率"时调用。
---

# 评测设计

先定义"怎样算做对"，再设计怎么做。没有评测方案，不进入实现。

## 两种规模，按需求大小选

- **轻**：10 条真实用例 + 硬规则逐条查。适合单点 AI 节点、内部工具。
- **全**：30 条以上，dev/holdout 约 7:3，给样本量与置信区间。适合对外、涉及资金或合规。

不要为了显得严谨给一个小需求套全套统计。

## 六件事

1. **结果标准**：每条用例的期望结果，取自业务里真实的动作取值（退款/拒绝/转人工），不是描述过程。
2. **硬规则**：权限、金额、合规这类不能出错的，单列、逐条查，任何一次违规算失败，不用通过率代替。
3. **用例来源**：real（真实案例）、expert（专家编写）、synthetic（合成）。合成必须标注，并经用户或专家确认才算证据。
4. **覆盖**：常规、边界、该做与不该做、转人工、注入与越权。
5. **dev/holdout**：holdout 只用于验收，不拿来调参；被调过就声明并补新的。
6. **阈值**：给 2–3 个方案与代价，由用户定；先说明样本量，再谈百分比。

**R3 人工基线门槛**：R3 方案定稿前，dev 集至少包含一条 `source=real` 且记录实际人工运行结果的用例。`manual_baseline_outcome` 填人工实际结果；仅写 `notes=manual-baseline` 不算基线证据。样本数量与代表性要求由用户在评测方案中确认。缺少该证据时，评测与方案不得定稿；保留 R3 路径判断，不改判为 R0/R2。此项由 reviewer 核对数据文件，`grade.py` 目前不自动验证该字段。

## 文件与打分

`evals/cases.csv` 列：`id,category,risk_level,expected_outcome,source,input,notes,split`；R3 dev 用例另需 `manual_baseline_outcome` 列，记录人工实际运行结果。

运行（将 `my-project` 和 `outputs.csv` 替换为实际项目名和输出文件名）：

```
python tools/grade.py projects/my-project/evals/cases.csv projects/my-project/evals/outputs.csv --split dev
```

轻模式也必须运行 `grade.py --split dev`，并在评测报告中呈现 `pass^k` 和 95% 置信区间；不能只报百分比。样本少于 30 条时，通过率只能当量级。

## 常见错误

- 只测"该做的"，不测"不该做的"。
- 用例有歧义，两个人会判出不同结果。
- 拿合成用例当真实表现。
- 样本很少却把通过率当精确值。
- 对着 holdout 调参。
