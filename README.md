# bazi

[![CI](https://github.com/ppp3936332-cmd/glowing-octo-spoon/actions/workflows/ci.yml/badge.svg)](https://github.com/ppp3936332-cmd/glowing-octo-spoon/actions/workflows/ci.yml)

确定性的八字排盘核心库：把公历时刻（北京时间）换算为年月日时四柱干支。

**只做历法换算，不含任何命理推断、吉凶判断或运势分析。** 所有结果都是可复现、可验证的确定性计算。

## 设计边界

- 年柱以**立春交接时刻**为界（非农历正月初一）
- 月柱以**十二节**为界（立春、惊蛰、清明……非十二气）
- 日柱以**北京时间 0 点**换日；23:00–24:00 为晚子时，日柱仍属当日
- 时柱用五鼠遁，晚子时（23 点）按次日日干起时柱
- 输入时间按北京时间（UTC+8），aware datetime 会自动转换

## 安装

```bash
pip install -e .
```

无第三方运行时依赖，仅需 Python 3.9+。

## 用法

```python
from bazi import from_string, from_datetime

chart = from_string("2024-02-10 12:00")
print(chart.year.name, chart.month.name, chart.day.name, chart.hour.name)
# 甲辰 丙寅 甲辰 庚午

print(chart.as_dict())
# {'moment': '2024-02-10 12:00:00', 'year': '甲辰', 'month': '丙寅',
#  'day': '甲辰', 'hour': '庚午', 'jie': '立春'}
```

传入带时区的时间会自动换算到北京时间：

```python
from datetime import datetime, timezone, timedelta

dt = datetime(2024, 2, 10, 4, 0, tzinfo=timezone.utc)  # 北京时间 12:00
chart = from_datetime(dt)
```

命令行：

```bash
python -m bazi "2024-02-10 12:00"
python -m bazi "2024-02-10 12:00" --json
```

底层工具函数也可直接使用：

```python
from bazi.ganzhi import ten_god, nayin
from bazi.calendar import solar_term_beijing

ten_god(0, 2)                   # '食神'（甲日见丙）
nayin(0, 0)                     # '海中金'（甲子）
solar_term_beijing(2024, 315)   # 2024 年立春的北京时间
```

## 精度与已知局限

节气计算基于 Meeus《Astronomical Algorithms》第 25 章的低精度太阳坐标算法，
ΔT 采用 10 年节点线性插值。**1900–2100 年内节气时刻误差通常在 ±15 分钟以内。**

因此，出生时刻若恰好落在某节气交接时刻前后约 15 分钟内，月柱或年柱可能与
高精度天文算法相差一柱。绝大多数出生时间不受影响。若需秒级精度，应接入
VSOP87 / JPL 星历级别的太阳位置算法。

基准测试数据由独立实现 [lunar_python](https://github.com/6tail/lunar-python) 导出，
覆盖固定边界案例与 40 个随机时间点（`tests/golden.json`）。

## 测试

```bash
python -m unittest discover -s tests -v
```

## 项目结构

```
src/bazi/
  __init__.py    公共 API
  calendar.py    儒略日、太阳黄经、节气时刻
  ganzhi.py      干支、五行、藏干、纳音、十神
  chart.py       四柱排盘主逻辑
  __main__.py    命令行入口
tests/
  test_bazi.py   回归测试
  golden.json    基准数据
```

## License

MIT
