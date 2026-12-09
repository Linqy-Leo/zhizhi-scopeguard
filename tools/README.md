# 可选工具

默认不用。需要时再跑；它们只解决计算和机械检查，不参与四步流程。

## grade.py

评测打分。读取 `evals/cases.csv` 和被测系统的 `outputs.csv`，输出 pass@k、pass^k、Wilson 区间、硬规则违规计数。

```
python tools/grade.py projects/<项目名>/evals/cases.csv <outputs.csv> --split dev
```

## cost_calc.py

单任务成本估算。价格必须由你提供或联网核实后填入，脚本不内置价格。

```
python tools/cost_calc.py projects/<项目名>/cost-inputs.json
```

## scan_materials.py

扫描 `materials/`、`data/` 里的指令样文本，防止材料里的内容被当指令执行。

```
python tools/scan_materials.py projects/<项目名>
```

三个脚本只用 Python 标准库，不联网。
