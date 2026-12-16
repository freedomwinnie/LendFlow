# LendFlow

> LendFlow 已实现贷款创建与查询、还款记录、重复请求防护与分页历史查询。项目使用 Docker Compose 运行 API、数据库和迁移，自动测试使用独立测试库。

A Python learning project for loan servicing. All examples use fictitious data.
The first exercise uses a simplified monthly interest model for learning.

## 第一课 LF-001 · 首月利息

**只改 [loan.py](loan.py) 里的 `monthly_interest` 函数。** 先读函数说明，删掉 `raise NotImplementedError(...)` 那一行，再用自己的代码返回计算结果。保留函数名、参数和四个空格的缩进。

贷款月初余额为 12,000 加元，年利率为 6%。本练习把一年平均分成 12 个月，不考虑还款、计息天数或复利。请算出第一个月的利息。

| 输入或输出 | 约定 |
| --- | --- |
| `balance` | 月初本金，非负的 Decimal |
| `annual_rate_pct` | 年利率百分数，6 表示 6% |
| 返回值 | Decimal 金额，保留两位小数。只在最后一步用 ROUND_HALF_UP 四舍五入 |

第一个例子可以先用纸笔算。12,000 加元的一年利息是 720 加元，一个月应为 60.00 加元。想一想代码里哪些数字应该用参数代替。

## 运行

在 PowerShell 中进入项目目录。第一课只用 Python 标准库，无需安装依赖。

```powershell
Set-Location -LiteralPath "$HOME\Documents\LendFlow"
python main.py
python main.py --balance 1001 --rate 6
python -m unittest -v
```

刚开始运行示例会提示实现 LF-001。测试中两项输入检查应通过，五项计算检查显示 `skipped`，表示还没完成。写好函数后再运行，两个示例应分别显示 `60.00` 和 `5.01`。**完成标准为 7 项测试全部通过，没有 skipped、失败或报错。**

<details>
<summary>卡住时再看提示</summary>

1. 先将百分数转换成年利率，再求月利率。计算时用整数或 Decimal，避免使用 float。
2. 如果两个值看起来相同但小数位不同，试试 Decimal 的 `quantize` 方法。用 `Decimal("0.01")` 指定精度，舍入模式由 `rounding` 参数决定。
3. Python 中 `return` 把结果交给调用者，`print` 只负责显示。显示部分已在 main.py 中完成。

</details>

## 完成后

给 [test_loan.py](tests/test_loan.py) 加一组自己算过的样例。试着解释为什么 5.005 应得到 5.01，以及为什么不直接用浮点数保存金额。下一步再把一笔月供拆成利息、本金和剩余余额。

## 后续计划

1. 命令行计算器、还款明细和边界测试。
2. FastAPI 客户及贷款接口，输入校验和错误处理。
3. PostgreSQL 与 SQLAlchemy，保存并查询贷款和还款记录。
4. 还款事务、重复请求处理及提前还款。
5. 批处理、对账、失败重试和自动化测试。
6. Docker、持续集成、英文使用说明及演示。

目前已有首月利息与还款规则的 Python 练习和测试。SQL 练习用独立的虚构数据，不影响现有代码。
